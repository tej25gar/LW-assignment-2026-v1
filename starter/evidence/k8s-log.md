# Q8 Kubernetes validation log

No cluster was created: the task owner explicitly prohibited k3s, `kind`, `k3d`, and `minikube` are not installed, and the current kubeconfig points to an external EKS context which was not touched. Therefore no kubectl output is fabricated.

Static review found and fixed, in discovery order:

1. **Pods would fail readiness / crash behavior.** `kubectl describe pod ...` would show the readiness probe targeting port `8000`, while `app.py` listens on `8090`. Fixed probe port to 8090 and added `/health` liveness probe.
2. **Pods would violate non-root policy.** `kubectl describe pod ...` would show `runAsNonRoot` combined with `runAsUser: 0`. Fixed to UID/GID 10001, matching the image.
3. **Insufficient memory and mutable unavailable image.** The 200 MB warm cache exceeds the 128 Mi limit and `Always` cannot retrieve a local image. Set 256Mi request/320Mi limit and immutable `invoicesvc:TJ-9Q4R7` with `IfNotPresent`.
4. **Service had no endpoints.** `kubectl get endpoints -n invoicesvc invoicesvc` would be empty because selector `invoice-svc` did not match label `invoicesvc`. Corrected selector and scaled to two replicas.

When a permitted local cluster is supplied, run:

```text
kubectl apply -f k8s/00-namespace.yaml -f k8s/secret.example.yaml -f k8s/deployment.yaml -f k8s/service.yaml
kubectl get pods,endpoints -n invoicesvc
kubectl port-forward -n invoicesvc svc/invoicesvc 8080:80
curl -s http://127.0.0.1:8080/version
```
