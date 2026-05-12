import requests
import asyncio

class Scheduler:
    def __init__(self, load_balancer):
        self.lb = load_balancer
        #i want to keep track of total requests and the failed ones
        self.metrics = {
            "total_requests": 0,
            "failed_requests": 0
        }

        # start heart beats to keep track of each worker wheather alive or dead
        self.lb.start_heartbeat()

    def handle_request(self, request):
        
        self.metrics['total_requests'] += 1
        response = None
        # get the response adn if failed so it's added to failed requests map
        response = self.lb.dispatch(request)
        if response is None or response.get('success') is False:
            self.metrics['failed_requests'] += 1

        return response

    
    def get_metrics(self):
        metrics = self.metrics.copy()
        metrics['worker_stats'] = self.lb.get_stats()
        return metrics