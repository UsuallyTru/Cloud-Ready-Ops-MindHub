# Cloud-Ready Ops

Final Project - IT Infrastructure & Operations.

The objective of this project is to design, deploy, configure, secure, and document a cloud infrastructure using AWS.

The current architecture includes:

* Custom VPC
* Public and private subnets
* Internet Gateway
* Public and private route tables
* Security Groups
* Public EC2 web server
* Private EC2 database server
* Nginx
* MySQL
* GitHub versioning
* Technical documentation

---

# Lab 1 - Network Design and Configuration

## 1. VPC

A custom VPC was created to contain and isolate the project infrastructure.

* **Name:** `CloudReady-VPC`
* **IPv4 CIDR:** `10.0.0.0/16`
* **Region:** `us-east-2` (Ohio)

---

## 2. Subnets

Two subnets were created inside the VPC.

### Public Subnet

* **Name:** `CloudReady-Subnet-Public`
* **CIDR:** `10.0.1.0/24`
* **Availability Zone:** `us-east-2a`
* **Automatic Public IPv4:** Enabled

The public subnet contains the web server.

### Private Subnet

* **Name:** `CloudReady-Subnet-Private`
* **CIDR:** `10.0.2.0/24`
* **Availability Zone:** `us-east-2a`
* **Automatic Public IPv4:** Disabled

The private subnet contains the database server.

The database server does not have direct access from the Internet.

---

## 3. Internet Gateway

An Internet Gateway was created and attached to the VPC.

* **Name:** `CloudReady-IGW`

The Internet Gateway allows the public subnet to communicate with the Internet.

---

## 4. Public Route Table

A public route table was created.

* **Name:** `CloudReady-RT-Public`

Internet route:

```text
Destination: 0.0.0.0/0
Target: CloudReady-IGW
```

The route table is associated only with:

```text
CloudReady-Subnet-Public
```

This makes the subnet public because it has a route to the Internet Gateway.

---

## 5. Private Route Table

A private route table was created.

* **Name:** `CloudReady-RT-Private`

The route table is associated only with:

```text
CloudReady-Subnet-Private
```

The private subnet does not have a direct route to the Internet Gateway.

The local VPC route allows internal communication between the public and private subnets.

---

## 6. Security Groups

Two Security Groups were created.

### CloudReady-SG-Web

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

SSH is restricted to the administrator public IP for security reasons.

### CloudReady-SG-DB

This Security Group protects the database server.

Inbound rules:

```text
SSH
Protocol: TCP
Port: 22
Source: CloudReady-SG-Web
```

```text
MySQL/Aurora
Protocol: TCP
Port: 3306
Source: CloudReady-SG-Web
```

The database does not allow direct public access.

Only resources using `CloudReady-SG-Web` can connect to the database through SSH and MySQL.

---

# Lab 2 - Compute and Web Server

## 1. EC2 Web Server

An Amazon EC2 instance was created for the web server.

* **Name:** `CloudReady-Web-Server`
* **Operating System:** Ubuntu Server
* **Instance Type:** `t3.micro`
* **Availability Zone:** `us-east-2a`
* **Subnet:** `CloudReady-Subnet-Public`
* **Security Group:** `CloudReady-SG-Web`
* **Private IPv4:** `10.0.1.195`
* **Key Pair:** `CloudReady-Key`

The EC2 instance was deployed in the public subnet because users need to access the web server from the Internet.

### Current Public IPv4

```text
3.144.122.86
```

> **Note:** The public IP can change if the EC2 instance is stopped and started again. The current IP must be verified before the final defense.

Current test URL:

```text
http://3.144.122.86
```

---

## 2. SSH Connection

The web server is remotely managed using SSH.

The private key is stored locally and is not included in this repository.

SSH uses:

```text
Protocol: SSH
TCP Port: 22
Authentication: Private Key
```

The SSH rule is restricted to the administrator public IP.

---

## 3. SSH Troubleshooting

During the first SSH connection attempt, the private key was rejected.

The following error was displayed:

```text
WARNING: UNPROTECTED PRIVATE KEY FILE!
Permissions for 'CloudReady-Key.pem' are too open.
```

### Cause

The `.pem` file inherited Windows permissions that allowed other users or groups to access the private key.

SSH considered the file insecure and ignored it.

### Solution

The key was moved to:

```text
C:\Users\nicol\.ssh\
```

Inherited permissions were removed and access was restricted to the current Windows user.

After correcting the permissions, the SSH connection worked successfully.

---

## 4. Nginx Installation

After connecting to the Ubuntu server through SSH, the package list was updated:

```bash
sudo apt update
```

Nginx was installed:

```bash
sudo apt install nginx -y
```

The service was verified with:

```bash
sudo systemctl status nginx
```

Nginx was successfully running.

---

## 5. Static Web Deployment

The web files are located in:

```text
/var/www/html
```

The static page was created using:

```bash
cd /var/www/html
sudo nano index.html
```

The page confirms that the AWS EC2 web server is online and working correctly.

The web server responds through:

```text
HTTP TCP/80
```

The deployment was successfully tested using the public IPv4 address.

---

# Lab 3 - Database and Versioning

## 1. Private Database Server

A second Amazon EC2 instance was created for the database.

* **Name:** `CloudReady-DB-Server`
* **Operating System:** Ubuntu Server
* **Instance Type:** `t3.micro`
* **Availability Zone:** `us-east-2a`
* **Subnet:** `CloudReady-Subnet-Private`
* **Security Group:** `CloudReady-SG-DB`
* **Private IPv4:** `10.0.2.95`
* **Public IPv4:** None
* **Database Engine:** MySQL

The database server is isolated in the private subnet and does not have a public IP address.

---

## 2. Private Server Access

The database EC2 instance cannot be accessed directly from the Internet.

The public web server is used as a jump host to reach the private database server.

SSH connection flow:

```text
Local PC
   |
   | SSH
   v
CloudReady-Web-Server
   |
   | Private SSH connection
   v
CloudReady-DB-Server
```

The private SSH key remains stored only on the local computer.

---

## 3. Temporary NAT Gateway

The private database server initially needed outbound Internet access to install MySQL and update the Ubuntu packages.

A temporary NAT Gateway was created in the public subnet.

The private route table temporarily used:

```text
0.0.0.0/0 -> CloudReady-NAT
```

This allowed the private EC2 instance to start outbound connections without assigning a public IP address to the database server.

The following commands were used:

```bash
sudo apt update
sudo apt install mysql-server -y
```

After the database configuration was completed:

* The NAT Gateway was deleted.
* The temporary route was removed.
* The associated Elastic IP was released.

The database server currently has no direct Internet access.

---

## 4. MySQL Configuration

The MySQL service was verified with:

```bash
sudo systemctl status mysql
```

MySQL was configured to listen on the private IPv4 address of the database server:

```text
bind-address = 10.0.2.95
```

The configuration is located in:

```text
/etc/mysql/mysql.conf.d/mysqld.cnf
```

After changing the configuration, MySQL was restarted:

```bash
sudo systemctl restart mysql
```

The MySQL service listens on:

```text
10.0.2.95:3306
```

---

## 5. Database Creation

The project database was created:

```sql
CREATE DATABASE cloudready_ops;
```

The database was selected with:

```sql
USE cloudready_ops;
```

The required table was created:

```sql
CREATE TABLE Empleados (
    id INT PRIMARY KEY,
    nombre VARCHAR(50)
);
```

A test record was inserted:

```sql
INSERT INTO Empleados (id, nombre)
VALUES (1, 'Administrador');
```

The data was verified using:

```sql
SELECT * FROM Empleados;
```

Expected result:

```text
+----+---------------+
| id | nombre        |
+----+---------------+
|  1 | Administrador |
+----+---------------+
```

---

## 6. Database User and Minimum Privilege

A dedicated MySQL user was created for the application.

The user can connect only from the private IPv4 address of the web server:

```text
10.0.1.195
```

The account was given only the required permissions on the `Empleados` table:

```text
SELECT
INSERT
```

The database password is not stored in this public repository.

This configuration follows the principle of minimum privilege.

---

## 7. Web Server to Database Test

The MySQL client was installed on the web server:

```bash
sudo apt install mysql-client -y
```

The connection from the web server to the private database server was tested using:

```bash
mysql -h 10.0.2.95 -u cloudready_app -p
```

After the connection:

```sql
USE cloudready_ops;
SELECT * FROM Empleados;
```

The query successfully returned:

```text
+----+---------------+
| id | nombre        |
+----+---------------+
|  1 | Administrador |
+----+---------------+
```

This confirms that:

* The web server can communicate with the private database.
* MySQL is working correctly.
* TCP port 3306 is correctly configured.
* The Security Groups are working correctly.
* The database is isolated from the Internet.
* Internal VPC communication is working.

---

## 8. SQL Script

The SQL structure used by the project is stored in:

```text
sql/database.sql
```

The file contains:

* Database creation
* Table creation
* Test record insertion

Database passwords and private credentials are not stored in GitHub.

---

# Architecture Diagram

The following diagram represents the base architecture designed for the project:

![Cloud-Ready Ops Architecture](diagrams/ArquitecturaCloudReady.drawio.png)

[View Architecture Diagram](diagrams/ArquitecturaCloudReady.drawio.png)

The diagram shows the main network design, including:

* The VPC
* Public subnet
* Private subnet
* Web server layer
* Database layer
* Security Groups
* Internal communication between the web server and the database

The NAT Gateway used during Lab 3 was temporary and is not part of the final project architecture.

---

# Repository Structure

```text
Cloud-Ready-Ops-MindHub/
│
├── README.md
├── .gitignore
│
├── diagrams/
│   └── ArquitecturaCloudReady.drawio.png
│
├── web/
│   └── index.html
│
└── sql/
    └── database.sql
```

Sensitive files such as private keys, passwords, and personal defense notes are excluded from GitHub using `.gitignore`.

---

# Security Decisions

The project applies several security practices:

* The database does not have a public IPv4 address.
* The database is located in a private subnet.
* MySQL port 3306 is allowed only from the web Security Group.
* SSH to the web server is restricted to the administrator public IP.
* SSH to the database is allowed only from the web Security Group.
* The private SSH key is not stored in GitHub.
* Database credentials are not stored in the public repository.
* A dedicated MySQL user is used instead of remote root access.
* The database user has limited permissions.
* Temporary Internet access for the database was removed after provisioning.

---

# Final Deliverables

Before the final defense, the project must include:

* Public GitHub repository with all required files.
* Architecture diagram.
* Complete `README.md`.
* Current public IP for testing.
* Web server responding through HTTP port 80.
* Database isolated in the private subnet.
* Required SQL table created.
* Technical English oral defense prepared.

---

# Project Status

* **Lab 1 - Network Design and Configuration:** Completed
* **Lab 2 - Compute and Web Server:** Completed
* **Lab 3 - Database and Versioning:** Completed
* **Web Server:** Operational
* **Private MySQL Database:** Operational
* **Web to Database Communication:** Verified
* **Architecture Diagram:** Completed
* **GitHub Repository:** In progress
* **Final Documentation:** In progress
* **Technical English Oral Defense:** In preparation

---

# Cloud-Ready Security Lab

As an extension of the infrastructure project, this repository now includes a controlled Blue Team/SOC demonstration built with Flask and Gunicorn behind Nginx, using the private MySQL database.

The lab provides an Attack Simulation Console and a SOC Analyst Console for three controlled scenarios: Brute Force, Unauthorized Access, and File Integrity. Its Cloud-Ready Detection Engine applies deterministic detection rules, persists security telemetry, streams real-time alerts through Server-Sent Events (SSE), and links evidence to analyst playbooks.

The attacks are simulated safely, while persistence, detection, and monitoring are real application behavior. The current implementation does not use an external SIEM and does not claim external Wazuh detection.

[View the Cloud-Ready Security Lab documentation](security-lab/README.md)
