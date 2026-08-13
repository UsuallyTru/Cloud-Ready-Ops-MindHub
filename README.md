# Cloud-Ready Ops

Final Project - IT Infrastructure & Operations.

The objective of this project is to design, deploy, configure, and document a cloud architecture using AWS.

The project currently includes:

* Network infrastructure
* Public web server
* Private network for the database
* Security Groups
* Technical documentation

More components will be added during the next labs.

---

## Lab 1 - Network Design and Configuration

### 1. VPC

A custom VPC was created to contain and isolate the project infrastructure.

* **Name:** `CloudReady-VPC`
* **IPv4 CIDR:** `10.0.0.0/16`
* **Region:** `us-east-2` (Ohio)

---

### 2. Subnets

Two subnets were created inside the VPC.

#### Public Subnet

* **Name:** `CloudReady-Subnet-Public`
* **CIDR:** `10.0.1.0/24`
* **Availability Zone:** `us-east-2a`
* **Automatic Public IPv4:** Enabled

The public subnet contains the web server.

#### Private Subnet

* **Name:** `CloudReady-Subnet-Private`
* **CIDR:** `10.0.2.0/24`
* **Availability Zone:** `us-east-2a`
* **Automatic Public IPv4:** Disabled

The private subnet will contain the database.

The database does not need direct access from the Internet.

---

### 3. Internet Gateway

An Internet Gateway was created and attached to the VPC.

* **Name:** `CloudReady-IGW`

The Internet Gateway allows resources in the public subnet to communicate with the Internet.

---

### 4. Public Route Table

A public route table was created.

* **Name:** `CloudReady-RT-Public`

The following route was added:

```text
Destination: 0.0.0.0/0
Target: CloudReady-IGW
```

The route table is associated only with:

```text
CloudReady-Subnet-Public
```

The private subnet does not have a direct route to the Internet Gateway.

---

### 5. Security Groups

Two Security Groups were created.

#### CloudReady-SG-Web

This Security Group protects the web server.

Inbound rules:

```text
HTTP
Protocol: TCP
Port: 80
Source: 0.0.0.0/0
```

```text
SSH
Protocol: TCP
Port: 22
Source: Administrator Public IP /32
```

HTTP is available from the Internet because users need to access the web server.

SSH is restricted to the administrator IP for security reasons.

#### CloudReady-SG-DB

This Security Group will protect the database.

At this stage, no inbound rules were added because the database service has not been deployed yet.

The database will not allow direct public access.

---

## Lab 2 - Compute and Web Server

### 1. EC2 Web Server

An Amazon EC2 instance was created for the web server.

* **Name:** `CloudReady-Web-Server`
* **Operating System:** Ubuntu Server
* **Instance Type:** `t3.micro`
* **Availability Zone:** `us-east-2a`
* **Subnet:** `CloudReady-Subnet-Public`
* **Security Group:** `CloudReady-SG-Web`
* **Key Pair:** `CloudReady-Key`

The EC2 instance was deployed in the public subnet because users need to access the web server from the Internet.

### Current Public IPv4

```text
3.144.122.86
```

> **Note:** The public IP can change if the EC2 instance is stopped and started again.

Current test URL:

```text
http://3.144.122.86
```

---

### 2. SSH Connection

The server is remotely managed using SSH.

The private key is stored locally and is not included in this repository.

Connection command:

```bash
ssh -i "$HOME\.ssh\CloudReady-Key.pem" ubuntu@3.144.122.86
```

The SSH connection uses:

```text
Protocol: SSH
TCP Port: 22
Authentication: Private Key
```

---

### 3. SSH Troubleshooting

During the first connection attempt, SSH rejected the private key.

The following error was displayed:

```text
WARNING: UNPROTECTED PRIVATE KEY FILE!
Permissions for 'CloudReady-Key.pem' are too open.
```

#### Cause

The `.pem` file inherited Windows permissions that allowed other users or groups to access the private key.

SSH considered the file insecure and ignored it.

#### Solution

The key was moved to:

```text
C:\Users\nicol\.ssh\
```

Inherited permissions were removed and access was restricted to the current user.

After correcting the permissions, the SSH connection worked successfully.

---

### 4. Nginx Installation

After connecting to the Ubuntu server through SSH, the package list was updated:

```bash
sudo apt update
```

Nginx was installed:

```bash
sudo apt install nginx -y
```

The service status was checked with:

```bash
sudo systemctl status nginx
```

Nginx was running correctly.

The default Nginx page was successfully accessed from the public IP using HTTP port 80.

---

### 5. Static Web Deployment

The web files are located in:

```text
/var/www/html
```

The HTML file was created with:

```bash
cd /var/www/html
sudo nano index.html
```

A static page was deployed to confirm that the AWS EC2 web server is online.

The final page was successfully accessed at:

```text
http://3.144.122.86
```

This confirms that:

* The EC2 instance is running.
* The public subnet is correctly configured.
* The Internet Gateway is working.
* The public route table is working.
* The Security Group allows HTTP traffic on port 80.
* Nginx is running correctly.
* The static website is deployed.

---

## Architecture Diagram

The following diagram represents the current AWS architecture of the project:

![Cloud-Ready Ops Architecture](diagrams/ArquitecturaCloudReady.drawio.png)

[View Architecture Diagram](diagrams/ArquitecturaCloudReady.drawio.png)

The diagram will be updated during the next labs so that it always matches the real AWS infrastructure.

---

## Repository Structure

```text
Cloud-Ready-Ops-MindHub/
│
├── README.md
├── .gitignore
│
├── diagrams/
│   └── ArquitecturaCloudReady.drawio.png
│
└── web/
    └── index.html
```

The repository structure may change as new labs and project components are added.

---

## Remaining Work

The project is still in progress.

The following tasks will be completed during the next labs:

* Deploy the database in the private subnet.
* Configure secure communication between the web server and the database.
* Create the required SQL table.
* Test the complete architecture.
* Update the architecture diagram with the final infrastructure.
* Complete the technical documentation.
* Confirm the final public IP used for testing.
* Prepare the Technical English oral defense.

---

## Final Deliverables

Before the final defense, the project must include:

* Public GitHub repository with all required project files.
* Architecture diagram matching the real AWS infrastructure.
* Complete `README.md` with the implementation steps and test public IP.
* Web server responding correctly through HTTP port 80.
* Database isolated in the private subnet with the required SQL table.
* Technical English oral defense prepared.

---

## Project Status

* **Lab 1 - Network Design and Configuration:** Completed
* **Lab 2 - Compute and Web Server:** Completed
* **Next Labs:** Pending
* **Database Deployment:** Pending
* **Final Integration and Testing:** Pending
* **Final Documentation:** In progress
* **Technical English Oral Defense:** In preparation
