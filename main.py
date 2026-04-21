from kubernetes import client, config, watch
import os, asyncio, logging
from dotenv import load_dotenv
from src.operator import run_operator

load_dotenv()
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s"
)


async def main():
    env = os.environ["ENV"]
    print(env)
    if env == "local":
        config.load_kube_config()
    elif env == "cluster":
        config.load_incluster_config()

    configuration = client.Configuration.get_default_copy()
    configuration.ssl_ca_cert = os.environ["REQUESTS_CA_BUNDLE"]
    client.Configuration.set_default(configuration)

    await run_operator()


if __name__ == "__main__":
    asyncio.run(main())
