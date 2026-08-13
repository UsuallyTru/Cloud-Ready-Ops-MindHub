# Cloud-Ready Ops

Trabajo Final Integrador - IT Infrastructure & Operations.

## Project Architecture

The project uses an AWS cloud architecture with a public subnet for the web server and a private subnet for the database.

### Network

- VPC: `CloudReady-VPC`
- VPC CIDR: `10.0.0.0/16`
- Public Subnet: `10.0.1.0/24`
- Private Subnet: `10.0.2.0/24`
- Region: `us-east-2` (Ohio)
- Availability Zone: `us-east-2a`

### Security

- `CloudReady-SG-Web`
  - HTTP 80 from the Internet
  - SSH 22 only from the administrator IP
- `CloudReady-SG-DB`
  - No public access

## Architecture Diagram

![Cloud-Ready Ops Architecture](diagrams/ArquitecturaCloudReady.drawio.png)

## Project Status

- Lab 1 - Network Design: Completed
- Lab 2 - Compute and Web Server: In progress
- Database: Pending