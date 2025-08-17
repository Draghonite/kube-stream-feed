#!/bin/bash
echo "--- Uninstalling Helm release ---"
helm uninstall my-postgres --ignore-not-found=true

echo "--- Deleting all possible PVCs for Postgres ---"
kubectl delete pvc data-my-postgres-postgresql-0 --ignore-not-found=true
kubectl delete pvc postgres-pvc --ignore-not-found=true

echo "--- Deleting old secret ---"
kubectl delete secret postgres-secret --ignore-not-found=true
kubectl delete secret kafka-secret --ignore-not-found=true

echo "--- Deleting old deployments to ensure a clean slate ---"
kubectl delete deployment auth-service-deployment --ignore-not-found=true
kubectl delete deployment post-service-deployment --ignore-not-found=true
kubectl delete deployment feed-service-deployment --ignore-not-found=true

echo "Cleanup complete."