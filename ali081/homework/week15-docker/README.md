# Professional Training — Week 15

## Docker and Containerization

**Student Name:** Alizada Mohammad  
**Student ID:** 20243120081  
**University:** Yunnan University  
**School:** School of Software Engineering  
**Course:** Professional Training — Intermediate Level  
**Instructor:** Ahmed Zahir

## 1. Introduction

This assignment demonstrates practical knowledge of Docker, Docker Compose, containerized applications, database connectivity, REST APIs and persistent data storage.

Five applications were developed using different technologies and deployment architectures.

## 2. Project Overview

| Assignment | Application | Technologies | Port |
|---|---|---|---|
| Exercise 1 | Personal Portfolio | HTML, CSS, JavaScript, Nginx | 8081 |
| Exercise 2 | Tech & AI Hub | WordPress, MySQL, Docker Compose | 8082 |
| Exercise 3 | StudentHub | PHP, Apache, MySQL | 8083 |
| Homework 5 | ReviewLens AI | Python, Flask, Scikit-learn | 8084 |
| Homework 6 | TaskFlow | JavaScript, Nginx, Flask, MySQL | 8085 |

## 3. Exercise 1 — Personal Portfolio

A personal portfolio website deployed inside an Nginx Docker container.

The website presents educational background, technical skills, software projects and professional interests.

Main concepts:

- Dockerfile creation
- Docker image building
- Container deployment
- Port mapping
- Container lifecycle management

## 4. Exercise 2 — WordPress

A WordPress technology website named Tech & AI Hub, deployed using separate WordPress and MySQL containers.

Main concepts:

- Docker Compose
- Database connectivity
- Environment variables
- Persistent Docker volumes
- Multi-container deployment

## 5. Exercise 3 — StudentHub

A student management application developed using PHP and MySQL.

Main features:

- Register students
- View student records
- Update student information
- Delete student records
- Search and dashboard statistics

## 6. Homework 5 — ReviewLens AI

A containerized machine learning application for English product review sentiment analysis.

The application uses TF-IDF feature extraction and Logistic Regression to classify reviews as positive or negative.

Main concepts:

- Machine learning model training
- Model serialization
- Flask web development
- REST API
- Python dependency management
- Docker deployment

The model is intended for educational demonstration and does not claim independently measured benchmark accuracy.

## 7. Homework 6 — TaskFlow

A multi-container task management application consisting of three independent services:

- Frontend: Nginx, HTML, CSS and JavaScript
- Backend: Python Flask REST API
- Database: MySQL

Main features include task creation, editing, deletion, completion, priorities, deadlines, search and filtering.

The services communicate through a Docker network, while database records are stored in a persistent volume.

## 8. Installation and Execution

Each project directory contains its own source code, Docker configuration and execution instructions.

For Docker Compose applications, copy `.env.example` to `.env` and configure unique local database passwords before starting the application.

## 9. Security

Actual database credentials are stored in private `.env` files and excluded from GitHub.

The `.env.example` files contain placeholder values only.

All applications are intended for local educational use rather than production deployment.

## 10. Testing Evidence

Application screenshots and Docker execution evidence are organized inside the screenshots directory of each project.

## 11. Conclusion

Through these exercises, I practiced building Docker images, managing containers, configuring Docker networks, connecting applications to databases, developing REST APIs and preserving application data through persistent volumes.

This assignment helped me understand how modern software applications can be packaged and deployed consistently using Docker and Docker Compose.