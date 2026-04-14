# Campus Buzz

A cloud-native campus event submission system built with containers and serverless functions on AWS.

## Architecture

- **Containers (Docker):** Presentation Service, Workflow Service, Data Service
- **Serverless (AWS Lambda):** Submission Event Function, Processing Function, Result Update Function
- **Storage:** DynamoDB
- **Messaging:** SNS

## Workflow

User submits event  Workflow Service creates record  SNS triggers Lambda chain  Processing Function applies rules  Result Update Function updates DynamoDB  User views result
