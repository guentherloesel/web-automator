# OpenFaaS Deployment to an Existing Kubernetes Cluster

This guide documents how to install OpenFaaS on an existing Kubernetes cluster
and deploy the `web-automator` function from this repository.

Use the official docs as the source of truth when commands change:

- [OpenFaaS CE Kubernetes deployment](https://docs.openfaas.com/deployment/kubernetes/)
- [faas-cli installation](https://docs.openfaas.com/cli/install/)
- [OpenFaaS YAML reference](https://docs.openfaas.com/reference/yaml/)
- [OpenFaaS secrets reference](https://docs.openfaas.com/reference/secrets/)
- [OpenFaaS Helm chart](https://github.com/openfaas/faas-netes/tree/master/chart/openfaas)

## Prerequisites

- An existing Kubernetes cluster.
- `kubectl` access to that cluster from this workstation.
- Docker or another local image builder supported by `faas-cli`.
- Registry credentials for the image configured in `stack.yaml`.
- An OpenAI API key for the `openai-api-key` OpenFaaS secret.

The current `stack.yaml` deploys:

- function name: `web-automator`
- handler directory: `./web-automator`
- image: `geegge/web-automator:latest`
- OpenFaaS gateway: `http://127.0.0.1:7445`
- required secret: `openai-api-key`

## Verify the Kubernetes Context

Confirm the local `kubectl` context points at the intended cluster:

```bash
kubectl config current-context
kubectl get nodes -o wide
kubectl get namespaces
```

Do not continue if the context points at a different cluster.

## Configure kubectl Access

This project assumes `kubectl` already works from this workstation. If access is
not configured yet, follow the cluster provider's kubeconfig instructions and
point `KUBECONFIG` at the local kubeconfig file.

```bash
export KUBECONFIG="$PWD/<cluster-kubeconfig>.yaml"
kubectl get nodes -o wide
```

Keep kubeconfig files private. They grant cluster access.

## Install Local Tools

This guide assumes `kubectl` and Helm are already installed on this workstation.
Install `faas-cli` if it is not available yet.

On macOS, install `faas-cli` with Homebrew:

```bash
brew install faas-cli
```

On Linux, install `faas-cli` with the OpenFaaS install script:

```bash
curl -sSL https://cli.openfaas.com | sudo -E sh
```

Confirm the tools are on your `PATH`:

```bash
kubectl version --client
helm version
faas-cli version
```

## Install OpenFaaS CE

Create the OpenFaaS namespaces:

```bash
kubectl apply -f https://raw.githubusercontent.com/openfaas/faas-netes/master/namespaces.yml
```

Add and update the OpenFaaS Helm repository:

```bash
helm repo add openfaas https://openfaas.github.io/faas-netes/
helm repo update
```

Install OpenFaaS Community Edition:

```bash
helm upgrade openfaas \
  --install openfaas/openfaas \
  --namespace openfaas \
  --set serviceType=ClusterIP
```

`serviceType=ClusterIP` keeps the OpenFaaS gateway inside the cluster. Use
`kubectl port-forward` for local admin access, or add an Ingress when the
gateway should be reachable in the local network.

Wait for the gateway rollout:

```bash
kubectl rollout status -n openfaas deploy/gateway
```

### Alternative: Install with arkade

OpenFaaS also supports `arkade` as a convenience installer. If you choose this
path, use it instead of the Helm commands above:

```bash
curl -sSL https://get.arkade.dev | sudo -E sh
arkade install openfaas-ce
arkade get faas-cli
```

## Forward the OpenFaaS Gateway

This repository's `stack.yaml` points at `http://127.0.0.1:7445`, so forward the
OpenFaaS gateway to local port `7445`.

```bash
kubectl port-forward -n openfaas svc/gateway 7445:8080
```

Keep the port-forward running while deploying or invoking the function from this
workstation.

## Expose the OpenFaaS Gateway with Ingress

To make the OpenFaaS gateway reachable from the local network, create an Ingress
that routes a local hostname to the `openfaas/gateway` service.

Replace `<openfaas-host>` with the hostname configured in local DNS.

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: openfaas-gateway
  namespace: openfaas
spec:
  ingressClassName: traefik
  rules:
    - host: <openfaas-host>
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: gateway
                port:
                  number: 8080
```

Apply the manifest:

```bash
kubectl apply -f <openfaas-gateway-ingress.yaml>
```

Verify the Ingress:

```bash
kubectl get ingress -n openfaas openfaas-gateway
```

OpenFaaS Basic Auth remains enabled. Until TLS is configured, credentials are
sent over plain HTTP, so keep HTTP access limited to trusted local networks.

## Log in to OpenFaaS

In another terminal:

```bash
export OPENFAAS_URL=http://127.0.0.1:7445
PASSWORD=$(kubectl get secret -n openfaas basic-auth -o jsonpath="{.data.basic-auth-password}" | base64 --decode; echo)
echo -n "$PASSWORD" | faas-cli login --username admin --password-stdin
```

## Configure the OpenAI Secret

Create a local `.env` file from `.env.dist` and set `OPENAI_API_KEY`.

```bash
cp .env.dist .env
```

Edit `.env` locally. Do not commit it.

Create or update the Kubernetes secret used by the function:

```bash
make create-secret-openai
```

Equivalent `kubectl` command:

```bash
kubectl -n openfaas-fn create secret generic openai-api-key \
  --from-literal=OPENAI_API_KEY="<openai-api-key>" \
  --dry-run=client -o yaml | kubectl apply -f -
```

The function reads the secret from `/var/openfaas/secrets/OPENAI_API_KEY`.

## Build, Push, and Deploy

Log in to the registry that owns the image configured in `stack.yaml`.

```bash
docker login
```

Then build, push, and deploy:

```bash
make build
make push
make deploy
```

The combined target is:

```bash
make all
```

Equivalent `faas-cli` commands:

```bash
faas-cli build -f stack.yaml
faas-cli push -f stack.yaml
faas-cli deploy -f stack.yaml
```

## Verify the Deployment

List deployed functions:

```bash
faas-cli list
```

Invoke the function through the forwarded gateway:

```bash
curl "http://127.0.0.1:7445/function/web-automator?URL=https://example.com&AI_OPTIMIZED=false&OUT=html"
```

For PDF output:

```bash
curl -o output.pdf "http://127.0.0.1:7445/function/web-automator?URL=https://example.com&AI_OPTIMIZED=false&OUT=pdf"
```

## Operational Notes

- Do not put API keys in `stack.yaml` environment variables. Use OpenFaaS
  secrets for sensitive values.
- `stack.yaml` currently uses the static image tag `latest`; make sure the
  cluster pulls the updated image after each deploy.
- `makefile` includes `.env`, so local make targets expect that file to exist.
- OpenFaaS CE has usage limits for commercial environments; check the official
  OpenFaaS CE documentation before production or commercial use.
- Kubernetes cluster installation is not covered here because this project
  assumes a working cluster and local `kubectl` access already exist.
- TLS, private registry pull secrets, and GitOps deployment are intentionally
  out of scope for this first guide.

## Troubleshooting

Check OpenFaaS namespaces:

```bash
kubectl get pods -n openfaas
kubectl get pods -n openfaas-fn
```

Check function logs:

```bash
faas-cli logs web-automator
```

If deployment cannot find `openai-api-key`, create the secret before deploying:

```bash
make create-secret-openai
```

If local deployment cannot reach OpenFaaS, confirm the port-forward is still
running and that `OPENFAAS_URL` is set to `http://127.0.0.1:7445`.
