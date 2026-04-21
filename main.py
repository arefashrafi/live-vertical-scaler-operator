from kubernetes import client, config, watch
import os
from dotenv import load_dotenv
from src.operator import run_operator

load_dotenv()


def main():
    env = os.environ["ENV"]
    if env == "local":
        config.load_kube_config()
    elif env == "cluster":
        config.load_incluster_config()

    run_operator()


if __name__ == "__main__":
    main()
