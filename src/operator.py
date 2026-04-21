import asyncio

from kubernetes import client, config, watch
from kubernetes.client import V1Pod
from .utils import get_current_namespace
import logging

ANNOTATION_BOOST_STATE = "cpu-booster.io/state"  # pending, active, reverted
ANNOTATION_BOOST_ENABLED = "cpu-booster.io/enabled"  # true, false
BOOST_DURATION = 30

logger = logging.getLogger(__name__)


async def run_operator():
    v1 = client.CoreV1Api()
    namespace = get_current_namespace()

    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, _watch_pods, v1, namespace, loop)


def _watch_pods(v1: client.CoreV1Api, namespace: str, loop: asyncio.AbstractEventLoop):
    w = watch.Watch()
    for event in w.stream(v1.list_namespaced_pod, namespace):
        pod: V1Pod = event["object"]  # type: ignore
        if event["type"] in ["ADDED", "MODIFIED"] and should_scale(pod):  # type: ignore
            logger.info(f"{pod.metadata.name}: running scaling command")
            asyncio.run_coroutine_threadsafe(apply_boost(v1=v1, pod=pod), loop)


async def apply_boost(v1: client.CoreV1Api, pod: V1Pod):
    logger.info(f"{pod.metadata.name}: applying boost")
    before = pod.spec.containers[0].resources
    v1.patch_namespaced_pod(
        name=pod.metadata.name,
        namespace=pod.metadata.namespace,
        body={
            "metadata": {"annotations": {ANNOTATION_BOOST_STATE: "active"}},
            # "spec": {
            #     "containers": [
            #         {
            #             "resources": {
            #                 "limits": {"cpu": "0"},
            #             },
            #         }
            #     ]
            # },
        },
    )

    await asyncio.sleep(BOOST_DURATION)

    v1.patch_namespaced_pod(
        name=pod.metadata.name,
        namespace=pod.metadata.namespace,
        body={
            "metadata": {"annotations": {ANNOTATION_BOOST_STATE: "completed"}},
            #           "spec": {"containers": [{"resources": before}]},
        },
    )

    logger.info(f"{pod.metadata.name}: completed scaling action")


def should_scale(pod: V1Pod):
    pod_status = pod.status.phase
    pod_name = pod.metadata.name
    annotations = pod.metadata.annotations

    # Todo: Need to check state if scaling should start or stop and be reverted.
    # I want to see if we can append state to the pods status field

    if (
        pod_status == "Running"
        and annotations.get(ANNOTATION_BOOST_ENABLED) == "true"
        and annotations.get(ANNOTATION_BOOST_STATE) in ["pending", None]
    ):
        logger.info(
            f"{pod_name} verified enabled and in state {annotations.get(ANNOTATION_BOOST_STATE)}"
        )
        return True
    return False
