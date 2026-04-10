def suggest_fix(test_name: str, error_message: str) -> str:
    context = f"{test_name} {error_message}".lower()
    if "timeout" in context or "timed out" in context:
        return "Likely API timeout -> increase timeout budget or inspect simulated latency and retry policy"
    if "assert" in context and "data" in context:
        return "Data inconsistency -> verify ETL seed data and downstream database state"
    if "rabbitmq" in context or "queue" in context:
        return "Async delivery issue -> confirm broker reachability, queue declaration, and consumer acknowledgements"
    if "403" in context or "401" in context or "token" in context or "auth" in context:
        return "Authorization failure -> verify mock credentials, token propagation, and protected route expectations"
    if "503" in context or "service disruption" in context:
        return "Transient dependency instability -> inspect retry behavior and simulator resilience endpoints"
    if "playwright" in context or "browser" in context:
        return "Browser automation issue -> confirm Playwright browser install and local process execution permissions"
    return "Unknown failure -> inspect orchestrator status, junit reports, and observability logs"
