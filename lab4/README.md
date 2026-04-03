# Lab 4 – Production Kubernetes Deployment

## Overview

This project deploys a machine learning inference API using FastAPI, Redis, Docker, Kubernetes (Minikube for development and EKS for production), Kustomize for configuration management, AWS ECR for container storage, and Istio VirtualService for external routing.

## Setup

Configure AWS SSO and verify access:

```bash
aws configure sso --profile ucberkeley-sso
aws sts get-caller-identity --profile ucberkeley-sso
aws sts get-caller-identity --profile ucberkeley-student
```

Authenticate Kubernetes to EKS:

```bash
aws eks update-kubeconfig --name datasci255-eks --profile ucberkeley-student
```

Login to ECR:

```bash
aws ecr get-login-password --region us-west-2 --profile ucberkeley-student | docker login --username AWS --password-stdin 650251712107.dkr.ecr.us-west-2.amazonaws.com
```

## Build and Push Image

Build image for EKS:

```bash
docker build --platform linux/amd64 -t lab:<TAG> .
```

Tag image:

```bash
docker tag lab:<TAG> 650251712107.dkr.ecr.us-west-2.amazonaws.com/brandontzou/lab:<TAG>
```

Push image:

```bash
docker push 650251712107.dkr.ecr.us-west-2.amazonaws.com/brandontzou/lab:<TAG>
```

## Deploy

Local development with Minikube:

```bash
kubectl config use-context minikube
kubectl apply -k .k8s/overlays/dev
kubectl get pods -n mkarch
kubectl get svc -n mkarch
minikube service lab-prediction-service -n mkarch --url
```

Production deployment on EKS:

```bash
kubectl config use-context arn:aws:eks:us-west-2:650251712107:cluster/datasci255-eks
kubectl apply -k .k8s/overlays/prod
kubectl get pods -n brandontzou
kubectl get svc -n brandontzou
kubectl get virtualservice -n brandontzou
```

## Test Endpoints

Base URL:

```text
https://brandontzou.mids255.com
```

Health check:

```bash
curl https://brandontzou.mids255.com/lab/health
```

Single prediction:

```bash
curl -X POST "https://brandontzou.mids255.com/lab/predict" \
-H "Content-Type: application/json" \
-d '{
  "MedInc": 8.3252,
  "HouseAge": 41.0,
  "AveRooms": 6.984127,
  "AveBedrms": 1.023810,
  "Population": 322.0,
  "AveOccup": 2.555556,
  "Latitude": 37.88,
  "Longitude": -122.23
}'
```

Bulk prediction:

```bash
curl -X POST "https://brandontzou.mids255.com/lab/bulk-predict" \
-H "Content-Type: application/json" \
-d '{
  "houses": [
    {
      "MedInc": 8.3252,
      "HouseAge": 41.0,
      "AveRooms": 6.984127,
      "AveBedrms": 1.023810,
      "Population": 322.0,
      "AveOccup": 2.555556,
      "Latitude": 37.88,
      "Longitude": -122.23
    }
  ]
}'
```
