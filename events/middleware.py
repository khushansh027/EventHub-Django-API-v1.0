import time

class RequestLoggingMiddleware:

    def __init__(self, get_response):
        # Django calls this once when the server starts
        # get_response is the next step in the pipeline (either the view or the next middleware)
        self.get_response = get_response

    def __call__(self, request):
        # --- BEFORE VIEW ---
        start_time = time.time()
        print(f"\n[REQUEST]  {request.method} {request.path}")

        # Call the next step in the pipeline (the view or the next middleware) and get the response
        response = self.get_response(request)

        # --- AFTER VIEW ---
        duration = time.time() - start_time
        print(f"[RESPONSE] {response.status_code} — completed in {duration:.3f}s\n")

        return response
