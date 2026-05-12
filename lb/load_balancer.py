import threading
import time
import requests


class LoadBalancer:

    def __init__(self, workers, heartbeat_interval=2, heartbeat_failures_to_dead=2):
        
        self.all_workers = list(workers)
        self.available_workers = list(workers)
        self.dead_workers = set()
        self.latency_sum =0
        self.index = 0
        self.lock = threading.Lock()
        self.worker_stats = {}
        self.health_failures = {}
        self.heartbeat_interval = heartbeat_interval
        self.heartbeat_failures_to_dead = heartbeat_failures_to_dead
        self._initialize_worker_stats(workers)
        self._initialize_health_failures(workers)
        self._stop_heartbeat = threading.Event()
        self._heartbeat_thread = None


    def update_latency(self,latency):
        self.latency_sum += latency

    def get_available_workers(self):
        return self.available_workers

    def get_dead_workers(self):
        return self.dead_workers
    
    def get_total_latency(self):
        return self.latency_sum

    
    def get_workers_status(self):
            status_report = []

            with self.lock:
                for worker in self.all_workers:
                    is_alive = worker in self.available_workers
                    status_report.append({
                        "worker": self._worker_key(worker),
                        "status": "ALIVE" if is_alive else "DEAD",
                        "healthy": is_alive
                    })
            print(status_report)


    def monitor_status(self):
        while not self._stop_heartbeat.is_set():

            with self.lock:
                output = ["\n--- Dashboard Snapshot ---"]
                for w in self.all_workers:

                    stat = "ALIVE" if w in self.available_workers else "DEAD"
                    output.append(f"{self._worker_key(w)}: {stat}")
                output.append("==------------------------====\n")

                print("\n".join(output))
            time.sleep(5)



    def _initialize_worker_stats(self, workers):
        for worker in workers:
            key = self._worker_key(worker)
            self.worker_stats.setdefault(key, {"requests": 0, "failed_requests": 0})


    def _initialize_health_failures(self, workers):
        for worker in workers:
            key = self._worker_key(worker)
            self.health_failures.setdefault(key, 0)


    def _worker_key(self, worker):
        if isinstance(worker, str):
            return worker
        if hasattr(worker, "worker_id"):
            return worker.worker_id
        return str(worker)


    def _record_request(self, worker_key, success):
        stats = self.worker_stats.setdefault(worker_key, {"requests": 0, "failed_requests": 0})
        stats["requests"] += 1
        if not success:
            stats["failed_requests"] += 1



    def _health_check_url(self, worker):
        if isinstance(worker, str):
            return f"{worker.rstrip('/')}/health"
        return None


    def _worker_is_available(self, worker):
        return worker in self.available_workers


    def _mark_worker_dead_no_lock(self, worker):
        if worker in self.available_workers:
            self.available_workers.remove(worker)

        self.dead_workers.add(worker)
        print(f"marking worker dead: {self._worker_key(worker)}")


    '''
    def _mark_worker_alive_no_lock(self, worker):
        if worker in self.dead_workers:
            self.dead_workers.remove(worker)
        if worker not in self.available_workers:
            self.available_workers.append(worker)
            print(f"worker recovered: {self._worker_key(worker)}")
    '''

    def _mark_worker_alive_no_lock(self, worker):
        if worker in self.dead_workers:
            self.dead_workers.remove(worker)

        if worker not in self.available_workers:
            self.available_workers.append(worker)
            # Sort or reset index to ensure the new worker is picked up
            self.available_workers.sort() 
            print(f"DEBUG: Worker {self._worker_key(worker)} re-added. Current pool: {len(self.available_workers)}")



    def mark_worker_dead(self, worker):
        with self.lock:
            self._mark_worker_dead_no_lock(worker)


    def mark_worker_alive(self, worker):
        with self.lock:
            self._mark_worker_alive_no_lock(worker)

        
    '''
    def get_next_worker(self):
        with self.lock:
            if not self.available_workers:
                return None
            #self.index %= len(self.available_workers)
            worker = self.available_workers[self.index]
            self.index = (self.index + 1) % len(self.available_workers)
            return worker
    '''

    def get_next_worker(self):
        with self.lock:
            if not self.available_workers:
                return None
            
            if self.index >= len(self.available_workers):
                self.index = 0
            print(self.index," :: ",self.available_workers)
            worker = self.available_workers[self.index]
            self.index = (self.index + 1) % len(self.available_workers)
            return worker
        

    def get_stats(self):
        return self.worker_stats


    # that is my main function here, i want to :
    def dispatch(self, request, retries=0):
            max_retries = len(self.all_workers)
            # first to fetch the next worker
            worker = self.get_next_worker()
            # if no workers left jsut return none
            if worker is None:
                return {
                    "success": False,
                    "id": request.id,
                    "error": "no available worker",
                    "latency": 0.0,
                    "worker": None
                }


            # worker
            worker_key = self._worker_key(worker)
            if isinstance(worker, str):
                try:
                    url = f"{worker.rstrip('/')}/infer"
                    # Use a reasonable timeout for the connection
                    response = requests.post(url, json={"id": request.id, "query": request.query}, timeout=300)

                    if response.status_code != 200:
                        print("erorr in response status")
                        raise RuntimeError(f"worker returned {response.status_code}: {response.text}")

                    result = response.json()
                    self._record_request(worker_key, result.get("success") is True)
                    print("status 200 OK, ")
                    return result

                except requests.RequestException as e:
                    print(f"[balancer] Worker {worker_key} failed. Marking dead and retrying...")
                    #self._record_request(worker_key, False)
                    self.mark_worker_dead(worker)

                    #check if we have retries left
                    if retries < max_retries:
                        # RECURSIVE call:try again with the next available worker
                        response = self.dispatch(request, retries + 1)
                        self.latency_sum += response['latency']
                        return response

                    else:
                        self._record_request(worker_key, False)
                        return {
                            "success": False,
                            "id": request.id,
                            "error": f"Max retries reached. Last error: {str(e)}",
                            "latency": 0.0,
                            "worker": worker
                        }
            else:
                #logic for non-string (local) workers
                result = worker.process(request)
                self._record_request(worker_key, result.get("success") is True)
                return result
        

    def start_heartbeat(self):
        if self._heartbeat_thread and self._heartbeat_thread.is_alive():
            return
        self._heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._heartbeat_thread.start()


    def stop_heartbeat(self):
        self._stop_heartbeat.set()
        if self._heartbeat_thread:
            self._heartbeat_thread.join(timeout=1)
    
    '''
    def _heartbeat_loop(self):
        while not self._stop_heartbeat.is_set():
            time.sleep(self.heartbeat_interval)
            for worker in list(self.all_workers):
                worker_key = self._worker_key(worker)
                health_url = self._health_check_url(worker)
                if health_url is None:
                    continue
                alive = False
                try:
                    response = requests.get(health_url, timeout=self.heartbeat_interval)
                    alive = response.status_code == 200 and response.json().get("status") == "active"
                except requests.RequestException:
                    alive = False

                with self.lock:
                    if alive:
                        self.health_failures[worker_key] = 0
                        self._mark_worker_alive_no_lock(worker)
                    else:
                        self.health_failures[worker_key] = self.health_failures.get(worker_key, 0) + 1
                        if self.health_failures[worker_key] >= self.heartbeat_failures_to_dead:
                            self._mark_worker_dead_no_lock(worker)
        '''

    def _heartbeat_loop(self):

        while not self._stop_heartbeat.is_set():

            time.sleep(self.heartbeat_interval)

            for worker in list(self.all_workers):

                worker_key = self._worker_key(worker)
                health_url = self._health_check_url(worker)
                if health_url is None: continue

                alive = False
                try:


                    response = requests.get(health_url, timeout=2)
                    if response.status_code == 200:
                        alive = True
                except requests.RequestException:
                    alive = False


                with self.lock:
                    if alive:
                        self.health_failures[worker_key] = 0
                        self._mark_worker_alive_no_lock(worker)
                    else:
                        self.health_failures[worker_key] += 1
                        if self.health_failures[worker_key] >= self.heartbeat_failures_to_dead:
                            self._mark_worker_dead_no_lock(worker)