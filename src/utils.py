from kubernetes import config


def get_current_namespace() -> str:
    try:
        with open("/var/run/secrets/kubernetes.io/serviceaccount/namespace") as f:
            return f.read().strip()
    except FileNotFoundError:
        _, active_context = config.list_kube_config_contexts()
        return active_context["context"].get("namespace", "default")
