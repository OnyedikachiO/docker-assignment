# Python To-Do Application with Docker and Redis

## Docker Hub Repository

https://hub.docker.com/r/kachex042/todo-app

## Application Description

This is a simple Python Flask To-Do application.
Users can add tasks, mark tasks as completed,
and delete tasks.

Redis is used to store task information persistently.

## Technologies Used

- Python
- Flask
- Redis
- Docker
- Docker Compose
- Docker Bridge Network
- Docker Named Volumes

## How to Build the Application

Build the Docker image using:

docker build -t kachex042/todo-app:v1 .

## How to Run the Application

Start the application and Redis using:

docker compose up -d --build

Access the application through:

http://localhost:5000

## How Docker Volumes Work

A named Docker volume called redis-data is
configured for the Redis container.

The volume is mounted at /data inside Redis.

Redis uses append-only persistence through
the --appendonly yes command.

This allows task information to survive
container recreation.

## How Containers Communicate

The Flask application and Redis container
are connected through a custom Docker
bridge network called todo-network.

The application communicates with Redis
using the service name redis on port 6379.

Docker's internal DNS resolves the service name.

## How to Start Using Docker Compose

Run:

docker compose up -d --build

To check running containers:

docker compose ps

To view application logs:

docker compose logs

To stop the application:

docker compose down

## Docker Hub Image

Pull the published image using:

docker pull kachex042/todo-app:v1

## Screenshots

The screenshots directory contains evidence of:

- Docker image build
- Docker images
- Docker Hub repository
- Docker volumes
- Docker networking
- Docker Compose deployment
