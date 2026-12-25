# GreenGrid Energy – Solar Farm Operations and Reliability Portal

## 1. Project Overview

GreenGrid Energy is a cloud-hosted Solar Farm Operations and Reliability Portal. It presents solar-facility generation and operational status, exposes application health and Prometheus metrics, and demonstrates a DevOps workflow for infrastructure provisioning, application deployment, monitoring, alerting, and rollback.

The current application uses **sample facility data**. It is a demonstration portal and is not connected to live solar-plant telemetry.

## 2. Project Objectives

- Display generation and operational status for multiple solar facilities.
- Provide application health, facility API, and Prometheus metrics endpoints.
- Provision AWS infrastructure using Terraform.
- Configure the Ubuntu server using Ansible.
- Package and run the Flask application using Docker.
- Run automated tests and build a Docker release artifact using GitHub Actions.
- Deploy approved release artifacts and support rollback using Ansible.
- Monitor the application and server using Prometheus, Node Exporter, and Grafana.
- Detect application failures and send notifications through Alertmanager.

## 3. Technology Stack

| Area | Technology |
|---|---|
| Application | Python, Flask, HTML, CSS |
| Testing | Pytest |
| Cloud platform | AWS EC2 |
| Infrastructure as Code | Terraform |
| Configuration management | Ansible |
| Containerization | Docker, Docker Compose |
| Continuous integration | GitHub Actions |
| Metrics collection | Prometheus, Node Exporter |
| Dashboards | Grafana |
| Alerting | Alertmanager, Python webhook receiver |
| Version control | Git, GitHub |
| Server operating system | Ubuntu 24.04 LTS |

## 4. Application Features

- Solar-facility operations dashboard.
- Total generation and offline-facility summary.
- Facility generation, target, and status information.
- Application health endpoint.
- JSON API for facility information.
- Prometheus metrics endpoint.
- Application version reporting.
- Controlled application-failure mode for alert testing.

## 5. Demonstration Facility Data

| Facility | Generation | Target | Status |
|---|---:|---:|---|
| Coimbatore Solar Park | 480 kW | 500 kW | Operational |
| Madurai Solar Park | 210 kW | 350 kW | Warning |
| Tirunelveli Solar Park | 0 kW | 400 kW | Offline |

**Demonstration summary:** 3 facilities, 690 kW total generation, and 1 offline facility. These values are sample data stored by the application; they do not represent live plant measurements.

## 6. Architecture and Workflow

```text
Developer
   |
   v
GitHub repository
   |
   v
GitHub Actions CI
   |  - Install dependencies
   |  - Run pytest
   |  - Build Docker image
   |  - Run image smoke test
   |  - Export and upload release artifact
   v
Manual artifact download and transfer
   |
   v
Ansible deployment / rollback
   |
   v
AWS EC2 (Ubuntu)
   |
   +--> Docker Engine
   |      |
   |      +--> Flask application
   |      +--> Prometheus
   |      +--> Node Exporter
   |      +--> Alertmanager
   |      +--> Python alert receiver
   |      +--> Grafana
   |
   +--> Prometheus scrapes application and host metrics
              |
              +--> Grafana dashboards
              |
              +--> Alert rules --> Alertmanager --> Webhook receiver
```

The current release workflow is **continuous integration plus manual artifact transfer and Ansible deployment**. It is not a fully automated AWS ECR-based deployment pipeline.

## 7. Repository Structure

```text
GreenGrid-Energy/
├── app/
│   ├── app.py
│   ├── __init__.py
│   ├── requirements.txt
│   ├── data/
│   │   └── facilities.json
│   ├── templates/
│   │   └── index.html
│   └── static/
│       └── style.css
├── tests/
│   └── test_app.py
├── terraform/
│   └── infrastructure/
│       ├── versions.tf
│       ├── providers.tf
│       ├── variables.tf
│       ├── main.tf
│       └── outputs.tf
├── ansible/
│   ├── inventory/
│   │   └── hosts.ini.example
│   ├── playbooks/
│   │   ├── site.yml
│   │   ├── deploy.yml
│   │   ├── rollback.yml
│   │   └── monitoring.yml
│   └── roles/
├── monitoring/
│   ├── prometheus.yml
│   ├── alert_rules.yml
│   ├── alertmanager.yml
│   ├── alert_receiver.py
│   └── grafana/
│       └── provisioning/
│           └── datasources/
│               └── prometheus.yml
├── .github/
│   └── workflows/
│       └── ci.yml
├── Dockerfile
├── docker-compose.yml
├── ansible.cfg
├── .dockerignore
├── .gitignore
└── README.md
```

Local-only files such as `ansible/inventory/hosts.ini`, Terraform variable/state files, SSH keys, `.env` files, and release archives should not be committed.

## 8. Application Endpoints

| Endpoint | Purpose |
|---|---|
| `/` | Solar operations dashboard |
| `/health` | Application health and deployed version |
| `/api/facilities` | Facility information and summary in JSON format |
| `/metrics` | Prometheus application metrics |

The application exports metrics including:

- `greengrid_http_requests_total` – HTTP request counter.
- `greengrid_request_duration_seconds` – request-duration histogram.
- `greengrid_application_healthy` – application health gauge.

## 9. Prerequisites

For local development and deployment, install or arrange access to:

- Python 3.10 or later and pip.
- Git.
- Docker Engine and Docker Compose plugin.
- Terraform.
- Ansible on the control machine.
- AWS CLI and authorized AWS credentials for the target account.
- An AWS EC2 key pair and its private key stored securely on the control machine.

The AWS identity must have permission to manage the required project infrastructure. The Terraform configuration may also depend on the pre-existing instance profile/role made available in the AWS lab account. Do not create or modify shared IAM resources unless explicitly authorized.

## 10. Local Setup and Testing

Clone the repository:

```bash
git clone https://github.com/bhavanis080805/GreenGrid-Energy-Project.git
cd GreenGrid-Energy
```

Create and activate a Python virtual environment, then install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r app/requirements.txt
pip install pytest
```

Run the test suite:

```bash
python -m pytest -v
```

Build a local Docker image:

```bash
docker build -t greengrid-portal:local .
```

Run it locally on port 8081:

```bash
docker run -d \
  --name greengrid-local \
  -p 8081:5000 \
  -e APP_VERSION=local \
  -e APP_FORCE_FAILURE=false \
  greengrid-portal:local
```

Open `http://localhost:8081` and check the health endpoint:

```bash
curl http://localhost:8081/health
```

## 11. AWS Infrastructure with Terraform

Terraform provisions the project's AWS infrastructure in the Mumbai region (`ap-south-1`). The provisioned resources include the project VPC, public subnet, Internet Gateway, route table and association, security group, and Ubuntu EC2 instance. The exact resources and variables are defined in `terraform/infrastructure/`.

Prepare the required local `terraform.tfvars` file and AWS authentication before running:

```bash
cd terraform/infrastructure
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
terraform output
```

Review the plan before applying it. Do not run `terraform destroy` against shared or unrelated resources. Keep `terraform.tfvars`, state files, saved plans, and credentials out of Git.

## 12. Configure the EC2 Server with Ansible

Create a local inventory file based on `ansible/inventory/hosts.ini.example`. Set the current EC2 public IP, SSH username, and the path to the private key on your control machine. The real inventory file is intentionally excluded from version control.

From the repository root, test access and configure the server:

```bash
ansible greengrid -m ping
ansible-playbook ansible/playbooks/site.yml
```

The configuration playbook installs and enables Docker and prepares the application directory on the Ubuntu server.

## 13. CI with GitHub Actions and Release Deployment

The workflow in `.github/workflows/ci.yml` performs the configured continuous-integration tasks, including dependency installation, pytest execution, Docker image build, container smoke test, and release-artifact upload.

The current deployment process is:

1. Push changes to the configured GitHub branch.
2. Check the GitHub Actions run and confirm the CI workflow succeeds.
3. Download the Docker release artifact from the successful workflow run.
4. Extract the release archive into the local `deployment/artifacts/` directory, using the filename expected by the deployment playbook (for example, `greengrid-portal-1.0.1.tar`).
5. From the repository root, run the deployment playbook with the appropriate release version:

```bash
ansible-playbook ansible/playbooks/deploy.yml -e deployment_version=1.0.1
```

The playbook transfers and loads the approved image, updates the remote deployment environment, recreates the application container, and checks application health.

**Deployment note:** The release artifact is transferred manually and deployed with Ansible. AWS ECR/OIDC-based automated deployment is not part of the current implementation.

## 14. Rollback

The rollback playbook switches the deployment to a previously loaded Docker image. The requested version must already be available on the EC2 server.

Example:

```bash
ansible-playbook ansible/playbooks/rollback.yml -e deployment_version=1.0.0
```

Verify the version and health afterward:

```bash
curl http://<EC2_PUBLIC_IP>/health
```

Replace `<EC2_PUBLIC_IP>` with the current public IP of the project instance.

## 15. Monitoring and Observability

Docker Compose runs the application and monitoring services on the GreenGrid Docker network:

- **Prometheus** scrapes application metrics, Node Exporter metrics, and its own metrics.
- **Node Exporter** exposes EC2 host CPU, memory, and other system metrics.
- **Grafana** displays metrics using a provisioned Prometheus data source.
- **Alertmanager** receives alerts generated by Prometheus and forwards webhook notifications.
- **Python alert receiver** accepts webhook notifications and records them in its container logs.

The Prometheus configuration and alert rules are stored in `monitoring/`. Grafana's Prometheus data source is provisioned from `monitoring/grafana/provisioning/datasources/`.

Deploy the monitoring stack from the repository root:

```bash
ansible-playbook ansible/playbooks/monitoring.yml
```

The playbook copies monitoring configuration and the Docker Compose file to the EC2 server, validates the Compose configuration, starts the monitoring services, and checks application, Prometheus, and Grafana health.

### Grafana dashboard panels

The GreenGrid dashboard contains these planned/created panels:

1. Application Health
2. HTTP Request Rate
3. API Latency – P95
4. HTTP 5xx Error Rate
5. Requests by Endpoint
6. EC2 Server CPU Usage
7. EC2 Server Memory Usage
8. Active Firing Alerts

### Access Grafana securely

Grafana is bound to the EC2 instance's loopback interface. Access it through an SSH tunnel rather than exposing its port publicly. On the control machine, run:

```bash
ssh -i /path/to/your-key.pem \
  -N -L 127.0.0.1:3003:127.0.0.1:3002 \
  ubuntu@<EC2_PUBLIC_IP>
```

Open `http://localhost:3003` in a browser. Use the Grafana administrator credentials configured in `/opt/greengrid/.env` on the EC2 server. Do not put the password in this README or in Git.

### Access Prometheus securely

In a separate terminal, create another SSH tunnel:

```bash
ssh -i /path/to/your-key.pem \
  -N -L 127.0.0.1:9094:127.0.0.1:9092 \
  ubuntu@<EC2_PUBLIC_IP>
```

Open `http://localhost:9094`. The target status page is `http://localhost:9094/targets`.

## 16. Controlled Failure and Alert Verification

The Flask application supports a controlled failure mode through the `APP_FORCE_FAILURE` environment variable. This is intended for testing and should be set back to `false` after the test.

On the EC2 server, edit `/opt/greengrid/.env` and change:

```dotenv
APP_FORCE_FAILURE=false
```

to:

```dotenv
APP_FORCE_FAILURE=true
```

Recreate only the application container:

```bash
cd /opt/greengrid
sudo docker compose up -d --no-deps --force-recreate greengrid-app
```

After Prometheus evaluates the configured alert rule, inspect the firing alert in Prometheus/Grafana and the webhook receiver logs:

```bash
sudo docker logs --tail 50 greengrid-alert-receiver
```

Restore normal operation immediately after the test:

```bash
sudo sed -i 's/^APP_FORCE_FAILURE=true$/APP_FORCE_FAILURE=false/' /opt/greengrid/.env
sudo docker compose up -d --no-deps --force-recreate greengrid-app
curl http://localhost/health
```

The health endpoint should report `healthy`. Alert recovery is subject to the Prometheus evaluation interval and Alertmanager notification timing. Confirm the resolved notification in the receiver logs and ensure the Grafana firing-alert count returns to zero.

## 17. Verification Summary

The following checks were performed during implementation:

- Pytest suite: 5 tests passed.
- Terraform initialization and validation completed; AWS infrastructure was provisioned.
- Ansible connectivity and server configuration succeeded.
- Docker image deployment to EC2 succeeded.
- Application rollback and redeployment were tested.
- GitHub Actions CI workflow completed successfully.
- Prometheus, Grafana, Node Exporter, Alertmanager, and the alert receiver were running on EC2.
- Prometheus scrape targets were verified as up.
- Grafana dashboard panels were created.
- Controlled application failure triggered a Prometheus alert.
- Alertmanager delivered a webhook notification; the receiver returned HTTP 200.
- The application was restored and `/health` returned healthy with version `1.0.1`.
- The facility API returned 3 sample facilities and a total generation of 690 kW.

These are implementation-time verification results. They do not imply live solar-plant integration or continuous production monitoring.

## 18. Security Notes

- Never commit AWS credentials, SSH private keys, `.env` files, Terraform state, saved Terraform plans, or release archives.
- Keep the real Ansible inventory local; commit only the example inventory template.
- Use a strong Grafana administrator password and keep it private.
- Keep Grafana, Prometheus, and Alertmanager ports bound to localhost and access them through SSH tunnels.
- Restrict SSH access in the AWS security group to authorized client IP addresses.
- Review Terraform plans and Ansible targets before applying changes, especially in shared AWS accounts.

## 19. Future Enhancements

- Integrate live solar-inverter and facility telemetry.
- Store historical generation data and provide trend reports.
- Add more detailed service-level indicators and alert rules.
- Add additional notification channels.
- Introduce protected deployment approvals and a fully automated deployment pipeline where permissions allow.
- Expand monitoring to additional renewable-energy facilities.

## 20. Conclusion

GreenGrid Energy demonstrates a practical DevOps workflow for a solar-farm operations portal. It combines cloud infrastructure provisioning, server configuration, containerized application deployment, CI, release rollback, metrics collection, dashboards, and alerting. The implementation provides a foundation that can be extended with live facility telemetry and additional reliability features.
