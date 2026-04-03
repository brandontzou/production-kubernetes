# Short Answer Questions

## What are the downsides of using `latest` as your docker image tag?

Using `latest` as a Docker image tag is problematic because it's not immutable and can change over time, making deployments non-reproducible. This makes debugging difficult since you cannot guarantee which version of the image is actually running. It also increases the risk of unintended updates in production if `latest` is overwritten with a new build.

## What does `kustomize` do for us?

Kustomize allows us to customize Kubernetes configurations without modifying the original base YAML files. It enables environment-specific overlays (e.g., dev vs. prod) by applying patches, changing namespaces, and updating image tags dynamically. This improves maintainability and ensures consistent, reusable deployment configurations.