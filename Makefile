IMAGE_NAME  ?= live-vertical-scaler-operator
IMAGE_TAG   ?= latest
NAMESPACE   ?= default
RELEASE     ?= live-vertical-scaler-operator
CA_CERT_PATH ?= /etc/pki/tls/certs/ca-bundle.crt

.PHONY: build push deploy undeploy template lint run run-podman kind-load

build:
	podman build -v $(CA_CERT_PATH):/tmp/host-ca-bundle.crt:ro -t $(IMAGE_NAME):$(IMAGE_TAG) .

push:
	podman push $(IMAGE_NAME):$(IMAGE_TAG)

deploy: build push
	helm upgrade --install $(RELEASE) ./helm \
		--namespace $(NAMESPACE) \
		--set image.repository=$(IMAGE_NAME) \
		--set image.tag=$(IMAGE_TAG)

undeploy:
	helm uninstall $(RELEASE) --namespace $(NAMESPACE)

template:
	helm template $(RELEASE) ./helm --namespace $(NAMESPACE)

lint:
	helm lint ./helm

run:
	uv run main.py

run-podman:
	podman run --rm -it $(IMAGE_NAME):$(IMAGE_TAG)

kind-load:
	podman save $(IMAGE_NAME):$(IMAGE_TAG) -o /tmp/$(IMAGE_NAME).tar
	kind load image-archive /tmp/$(IMAGE_NAME).tar
	rm -f /tmp/$(IMAGE_NAME).tar
