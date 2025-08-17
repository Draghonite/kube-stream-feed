# Kube Stream Feed: A Real-Time Status Dashboard

Kube Stream Feed is a full-stack application demonstrating a real-time, event-driven architecture using Python, React, PostgreSQL, and Kafka. The project is designed to be deployed on Kubernetes (Minikube).

It features a simple web interface where users can post status updates for different services. These updates are persisted in a database and streamed in real-time to all connected clients using WebSockets.

### Application Preview

Users can post new status updates using a simple form.

<img src="./assets/screenshot-form.png" alt="A web form with fields for Service Name, Status Update, and a dropdown for status level (INFO, WARN, ERROR)" style="max-width: 400px" />

All status updates are streamed to the "Live Feed" in real-time for all connected clients to see.

<img src="./assets/screenshot-live-feed.png" alt="A live feed of status updates, with color-coded borders indicating the status level" style="max-width: 400px" />

---
## Architecture

The application is composed of three backend microservices and a frontend client:
* **Auth Service:** A FastAPI service responsible for user registration (stubbed).
* **Post Service:** A FastAPI service that handles creating new status posts, saving them to PostgreSQL, and publishing an event to a Kafka topic.
* **Feed Service:** A FastAPI service that consumes events from the Kafka topic and broadcasts them via WebSockets to all connected clients.
* **Client:** A React single-page application that provides the user interface for posting and viewing live status updates.

---
## Prerequisites

Before you begin, ensure you have the following installed:
* **Docker** & **Docker Compose**
* **Minikube**
* **Helm**
* **kubectl**

You will also need:
* A **Docker Hub** account to push your images.
* A **Confluent Cloud** account for a managed Kafka cluster.

Start by creating an `.env` file from the provided `.env.example`, replacing the example values.

---
## Kubernetes Deployment (Minikube)

This guide will walk you through deploying the entire application stack to your local Minikube cluster.

### 1. Start Minikube

Start your Minikube cluster with sufficient resources.

```bash
minikube start --memory=8g --cpus=4
```

### 2. Create Kubernetes Secrets
We will store sensitive credentials securely in the cluster using Kubernetes Secrets.

A. Create the PostgreSQL Secret
This secret holds the password for your database. Replace 'YOUR_CHOSEN_PASSWORD' with a secure password
```bash
kubectl create secret generic postgres-secret --from-literal=password='YOUR_CHOSEN_PASSWORD'
```
B. Create the Kafka Secret
This secret holds the credentials for your Confluent Cloud cluster. Replace placeholder values with your actual Confluent Cloud credentials
```bash
kubectl create secret generic kafka-secret \
  --from-literal=bootstrap_servers='YOUR_API_URL' \
  --from-literal=api_key='YOUR_API_KEY' \
  --from-literal=api_secret='YOUR_API_SECRET'
```

### 3. Build and Push Docker Images
Build the Docker images for your services and push them to Docker Hub.

```bash
# Make sure you are logged into Docker
docker login

# Build images using Docker Compose
docker-compose build

# Tag the images with your Docker Hub ID
# Replace 'DOCKER_ID' with your username
docker tag kube-stream-feed-auth-service DOCKER_ID/auth-service:latest
docker tag kube-stream-feed-post-service DOCKER_ID/post-service:latest
docker tag kube-stream-feed-feed-service DOCKER_ID/feed-service:latest

# Push the images
docker push DOCKER_ID/auth-service:latest
docker push DOCKER_ID/post-service:latest
docker push DOCKER_ID/feed-service:latest
```
#### Note: Ensure the image: fields in your app-deployment.yml file match the image names you just pushed (e.g., image: DOCKER_ID/post-service:latest).

### 4. Deploy PostgreSQL
We will use Helm to deploy a PostgreSQL database into the cluster.

```bash
# Add the Bitnami Helm repository
helm repo add bitnami [https://charts.bitnami.com/bitnami](https://charts.bitnami.com/bitnami)
helm repo update

# Install PostgreSQL using the same password from your secret
# Replace 'YOUR_CHOSEN_PASSWORD' with the same password from Step 2A
helm install my-postgres bitnami/postgresql \
  --set auth.username=myuser \
  --set auth.database=mydatabase \
  --set auth.password=YOUR_CHOSEN_PASSWORD
```

### 5. Deploy the Application
Apply the unified deployment configuration to your cluster.

```bash
kubectl apply -f app-deployment.yml
```
Wait for all pods to enter the Running state by watching with kubectl get pods -w.

### 6. Connect, Run, and Test
To access the services from your local machine, we'll use kubectl port-forward.

A. Start Port Forwarding
Open two separate terminal windows and run the following commands (one in each).

```bash
# In Terminal 1:
kubectl port-forward deployment/post-service-deployment 8001:8001
```

```bash
# In Terminal 2:
kubectl port-forward deployment/feed-service-deployment 8002:8002
```

B. Run the Web Client
In a third terminal, navigate to the client directory and start the React development server.

```bash
cd client/
npm install
npm run dev
```

Your browser should open to the web application. You can now post updates and see the feed update in real-time.

C. Test the API directly (Optional)
In a fourth terminal, you can test the post-service directly with curl.

```bash
curl -v -X POST [http://127.0.0.1:8001/posts/](http://127.0.0.1:8001/posts/) \
-H "Content-Type: application/json" \
-d '{"username": "curl-test", "content": "direct API call", "statusLevel": "INFO"}'
```

## Local Development with Docker Compose
For a lightweight local development environment that doesn't use Kubernetes, you can run the entire stack with Docker Compose.

Create a .env file in the project root with your credentials (see the provided template for the required variables).

Run `docker-compose up --build`.

## Cleanup
To tear down the deployment and clean up your Minikube cluster, run the following commands.

```bash
chmod +x cleanup.sh
./cleanup.sh
```