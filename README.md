# Azure AKS IoT Platform POC

[![Terraform](https://img.shields.io/badge/Terraform-v1.6+-623CE4?logo=terraform)](https://www.terraform.io/)
[![Azure](https://img.shields.io/badge/Azure-AKS%20%7C%20App%20Gateway%20%7C%20Front%20Door-0078D4?logo=microsoftazure)](https://azure.microsoft.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-1.28+-326CE5?logo=kubernetes&logoColor=white)](https://kubernetes.io/)
[![Intune](https://img.shields.io/badge/Intune-IoT%20Device%20Mgmt-0078D7?logo=microsoft)](https://learn.microsoft.com/en-us/mem/intune/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> Terraform-provisioned AKS platform with Azure App Gateway ingress, Front Door CDN/WAF, and Intune-managed Windows 11 IoT Enterprise device fleet simulation for secure biometric workloads.

---

## Architecture

```mermaid
graph TB
    subgraph "Internet / Edge"
        A[Azure Front Door - CDN + WAF] -->|TLS Termination| B[Azure App Gateway]
        I[Windows 11 IoT Devices] -->|Intune Managed| J[Biometric Data Upload]
    end

    subgraph "Azure Cloud"
        subgraph "Resource Group: rg-iot-platform-poc"
            subgraph "Virtual Network"
                C[App Gateway Subnet /24]
                D[AKS Subnet /24]
            end
            subgraph "AKS Cluster"
                E[Biometric API Pods]
                F[Device Registry Pods]
                G[Health Checks]
            end
            H[Azure Container Registry]
            K[Azure Key Vault]
        end
    end

    B -->|Route to Backend| E
    J -->|HTTPS via Front Door| A
    E -->|Pull Images| H
    E -->|Fetch Secrets| K
    F -->|Device Telemetry| G

    style A fill:#0078D4,color:#fff
    style B fill:#0078D4,color:#fff
    style I fill:#00BCF2,color:#fff
    style E fill:#326CE5,color:#fff
    style K fill:#FFB900,color:#000
```

## What This Demonstrates

| Skill Area | Implementation |
|---|---|
| **Terraform IaC** | AKS, App Gateway, Front Door, VNet, NSG, Key Vault provisioned declaratively |
| **Azure App Gateway** | Layer-7 load balancing with backend health probes and path-based routing |
| **Azure Front Door** | Global CDN with WAF policy enforcement and TLS termination |
| **AKS / Kubernetes** | Deployment with RBAC, pod security, health probes, resource limits |
| **Windows 11 IoT / Intune** | Simulated Intune compliance policies, Update Rings, device monitoring configs |
| **Biometric Security** | Key Vault integration, non-root containers, network policies |
| **Automated Testing** | 15+ pytest tests covering Terraform config, K8s manifests, app endpoints, and Intune policies |

## Project Structure

```
POC_Project/
├── README.md
├── terraform/
│   ├── main.tf              # AKS, App Gateway, Front Door, Key Vault, VNet
│   ├── variables.tf         # Configurable parameters
│   └── outputs.tf           # Cluster, gateway, and Front Door outputs
├── k8s/
│   ├── deployment.yaml      # Biometric API with health probes & security context
│   ├── service.yaml         # ClusterIP service for App Gateway backend
│   ├── ingress.yaml         # App Gateway ingress controller routing
│   └── network-policy.yaml  # Pod-level network isolation for biometric workloads
├── intune/
│   ├── compliance-policy.json   # Windows 11 IoT Enterprise compliance baseline
│   └── update-ring.json         # Intune Update Ring configuration
├── pipelines/
│   ├── azure-pipelines.yml      # CI/CD: build, scan, deploy to AKS
│   └── terraform-pipeline.yml   # IaC: plan, apply with approval gates
├── app/
│   ├── main.py              # Flask biometric API with device registry
│   ├── Dockerfile           # Multi-stage Docker build
│   └── requirements.txt     # Python dependencies
└── tests/
    ├── test_app.py           # Application endpoint tests
    ├── test_terraform.py     # Terraform config validation
    ├── test_k8s.py           # Kubernetes manifest validation
    └── test_intune.py        # Intune policy validation
```

## Prerequisites

- [Terraform >= 1.6](https://www.terraform.io/downloads)
- [Azure CLI >= 2.53](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli)
- [kubectl >= 1.28](https://kubernetes.io/docs/tasks/tools/)
- [Docker >= 24.0](https://docs.docker.com/get-docker/)
- [Python >= 3.11](https://www.python.org/downloads/)
- Azure subscription with Contributor access
- Microsoft Intune licence (for device management features)

## Quick Start

### 1. Clone and Configure

```bash
git clone <repository-url>
cd POC_Project
```

### 2. Provision Infrastructure

```bash
cd terraform
terraform init
terraform plan -var="resource_group_name=rg-iot-platform-poc" \
               -var="location=uksouth"
terraform apply -auto-approve
```

### 3. Build and Deploy Application

```bash
# Authenticate to ACR
az acr login --name $(terraform output -raw acr_name)

# Build and push
docker build -t $(terraform output -raw acr_login_server)/biometric-api:latest ./app
docker push $(terraform output -raw acr_login_server)/biometric-api:latest

# Connect to AKS
az aks get-credentials --resource-group rg-iot-platform-poc \
                       --name $(terraform output -raw cluster_name)

# Deploy
kubectl apply -f k8s/
```

### 4. Run Tests

```bash
pip install -r app/requirements.txt pytest pyyaml
pytest tests/ -v
```

## Security Considerations

- Container runs as non-root user (UID 1000)
- Network policies isolate biometric workload pods
- Azure Key Vault for secret management (no hardcoded credentials)
- Front Door WAF blocks OWASP Top 10 attacks
- App Gateway health probes validate backend availability
- Intune compliance policies enforce BitLocker, Secure Boot, and TPM 2.0

## License

MIT
