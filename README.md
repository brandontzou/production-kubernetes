# Lab 4: Deploying Kubernetes to the Cloud

<p align="center">
    <!--FAST API-->
        <img src="https://user-images.githubusercontent.com/1393562/190876570-16dff98d-ccea-4a57-86ef-a161539074d6.svg" width=10% alt="FastAPI">
    <!--PLUS SIGN-->
        <img src="https://user-images.githubusercontent.com/1393562/190876627-da2d09cb-5ca0-4480-8eb8-830bdc0ddf64.svg" width=10% alt="Plus">
    <!--REDIS LOGO-->
        <img src="https://user-images.githubusercontent.com/1393562/190876644-501591b7-809b-469f-b039-bb1a287ed36f.svg" width=10% alt="Redis">
    <!--PLUS SIGN-->
        <img src="https://user-images.githubusercontent.com/1393562/190876627-da2d09cb-5ca0-4480-8eb8-830bdc0ddf64.svg" width=10% alt="Plus">
    <!--KUBERNETES-->
        <img src="https://user-images.githubusercontent.com/1393562/190876683-9c9d4f44-b9b2-46f0-a631-308e5a079847.svg" width=10% alt="Kubernetess">
    <!--PLUS SIGN-->
        <img src="https://user-images.githubusercontent.com/1393562/190876627-da2d09cb-5ca0-4480-8eb8-830bdc0ddf64.svg" width=10% alt="Plus">
    <!--AWS-->
        <img src="https://upload.wikimedia.org/wikipedia/commons/9/93/Amazon_Web_Services_Logo.svg" width=10% alt="AWS">
</p>

- [Lab 4: Deploying Kubernetes to the Cloud](#lab-4-deploying-kubernetes-to-the-cloud)
  - [Lab Overview](#lab-overview)
  - [Lab Setup](#lab-setup)
  - [Lab Objectives](#lab-objectives)
    - [Deployment Requirements](#deployment-requirements)
    - [Documentation Requirements](#documentation-requirements)
  - [Submission](#submission)
  - [Grading](#grading)
  - [Time Expectations](#time-expectations)
  - [Helpful Tips](#helpful-tips)
    - [How to approach this lab](#how-to-approach-this-lab)
    - [Understanding the Cloud Landscape](#understanding-the-cloud-landscape)
    - [Useful Commands](#useful-commands)
      - [Hitting `/bulk-predict` API endpoint](#hitting-bulk-predict-api-endpoint)
      - [Using non-`latest` tags for production deployment](#using-non-latest-tags-for-production-deployment)
      - [Generate and apply kustomize files](#generate-and-apply-kustomize-files)
      - [Various `Istio`/`External-DNS` lookups](#various-istioexternal-dns-lookups)
      - [Miscellaneous commands](#miscellaneous-commands)
    - [Developing on Apple Silicon](#developing-on-apple-silicon)
  - [Understanding Kustomize](#understanding-kustomize)
  - [Reviewing in AWS Portal](#reviewing-in-aws-portal)
  - [Authenticating to AWS with the CLI](#authenticating-to-aws-with-the-cli)
    - [Before Starting](#before-starting)
    - [Configuring SSO](#configuring-sso)
    - [Using the SSO profile to Assume a student specifc role](#using-the-sso-profile-to-assume-a-student-specifc-role)
    - [Using the student specific role by default](#using-the-student-specific-role-by-default)
    - [Session Expiration and Login](#session-expiration-and-login)

## Lab Overview

The goal of `lab4` is to deploy your application to an online cloud provider as well as:

- Use [Kustomize](https://kustomize.io/) to enable a consistent approch to deploying between `Minikube` and `Elastic Kubernetes Service (EKS)`
- Properly tag your aplication image with best practice in mind.
- Push your API image to `Elastic Container Registry (ECR)` to enable deploying your application in a secure way to a production cluster
- Deploy your application to `EKS` using `istio` and `kustomize`
  - In your local environment you __will not__ use  `istio` (this is why we use `kustomize`)

Additionally the following have been handled for you automatically:

- DNS (`{namespace}.mids255.com` using `external-dns`)
- TLS Cert (ACM generated certifcates generated)
- HTTP -> HTTPS redirection `Application Load Balancer (ALB)`
- Istio Gateway for DNS registration and ALB handoff `istio-gateway`

No changes to your FastAPI/past application will be required for this lab, this is solely about deploying your application to the cloud.

## Lab Setup

- [ ] Copy your code from lab 3 into a new lab folder `lab4`. You will use the same model you trained in previous labs
- [ ] Install [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) on your local machine
- [ ] Login to AWS Console (<https://ucberkeley.awsapps.com/start/#/>)
- [ ] Utilize the following commands to setup your local system to work with our AWS account
  - [ ] Authenticate to AWS with your `@berkeley.edu` email
    - [ ] See [Authenticating to AWS with the CLI](#authenticating-to-aws-with-the-cli)
  - [ ] Authenticate to the `EKS` cluster
    - `aws eks update-kubeconfig --name datasci255-eks --profile ucberkeley-student`
  - [ ] Change your kubernetes context between the `EKS` cluster and `minikube`
    - `kubectl config use-context minikube`
    - `kubectl config use-context arn:aws:eks:us-west-2:650251712107:cluster/datasci255-eks`
  - [ ] Login to `ECR` repository
    - `aws ecr get-login-password --region us-west-2 --profile ucberkeley-student | docker login --username AWS --password-stdin 650251712107.dkr.ecr.us-west-2.amazonaws.com`
- [ ] Get your kubernetes namespace prefix, referred to as `$NAMESPACE` or `$IMAGE_PREFIX`
  - DNS Normalized form of your `@berkeley.edu` email address, DNS does not allow for `_` or `.`
  - Change `_` or `.` to `-`.
    - `winegarj@berkeley.edu` -> `winegarj`
    - `test_123.4@berkeley.edu` -> `test-123-4`
- [ ] Modify the provided `submission-namespace.yaml` file so that the `my-namespace` key has its value set to your namespace which you deployed your resources to.

> [!Caution]
> We will use the `submission-namespace.yaml` file to run the autograder against your deployment in AWS. Modifying this value to anything other than your own is considered academic dishonesty and will result in an automatic 0% on the assignment.

## Lab Objectives

### Deployment Requirements

- [ ] Review the supplied `.k8s` directory in your repo
- [ ] Modify the provided files in `.k8s/overlays/dev` to allow for local development
- [ ] Modify the provided files in `.k8s/overlays/prod` to allow deployment your EKS namespace

> [!TIP]
> You should not be modifying any of the files in the `base` folder, you should only be modifying the files in the `overlays` folder. You will need to make at least some modification to each file in the prod overlay.

- [ ] Review the stubs for production and make any changes required
  - A `VirtualService` will be required for `EKS`
  - Review [this documentation from istio about how a Virtual Service works](https://istio.io/latest/docs/reference/config/networking/virtual-service/)
- [ ] Push your image to a namespaced location in `ECR`
  - The name for your image should be `lab`
  - The tag for your image should be the "short" hash of the last commit you have made before pushing your image
    - Example:
      - `650251712107.dkr.ecr.us-west-2.amazonaws.com/winegarj/lab:ae2e838`
    - It is good practice to commit your code before building the image. Using the short git hash as the tag, you can then cross reference your built image to the code that you have committed in your repo.
    - You can build this as a bash script:
      1. Get the short commit hash from the git CLI
      2. Save that value into a variable
      3. Build your docker image
      4. Tag your image
      5. Push your image to the registry
  - [Check out this documentation from AWS on pushing images to ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html)
- [ ] Deploy your application in `EKS`
- [ ] Be able to get a prediction from your API in `EKS`
  - You will automatically be able to access your API at `$NAMESPACE.mids255.com/lab/{docs,predict,health,bulk-predict}` if you configured everything appropriatly.
  - This is based on the `VirtualService` defined.

> [!TIP]
> We recommend writing a bash script that does the process of building, pushing, and deploying your project as this will enable you to be more efficient with your time.

### Documentation Requirements

- [ ] Create a `README.md` for how to deploy your application
- [ ] An example curl request we can use to test against the `$NAMESPACE.mids255.com/lab/predict` and `$NAMESPACE.mids255.com/lab/bulk-predict` endpoints that meets your request model in your API
- [ ] Answer the questions in `SHORT-ANSWER.md`

## Submission

All code will be graded off your deployment in AWS.

## Grading

Grades will be given based on the following:

|       __Criteria__        |             __0%__             |                            __50%__                            |                               __90%__                               |                              __100%__                               |
|:------------------------: |:-----------------------------: |:------------------------------------------------------------: |:------------------------------------------------------------------: |:------------------------------------------------------------------: |
|         _Functional API_  | No Endpoints Work              | Some Endpoints Functional                                     | Most Endpoints Functional                                           | All Criteria Met                                                    |
|  _Kubernetes Deployment_  | Deployment not in Cloud        | Deployments exist but lack key functionality                  | Kubernetes deployment mostly functional                             | All Criteria Met                                                    |
|           _Docker Image_  | No Docker Image pushed to ECR  | Docker Image uses latest tag only                             | Docker Image uses hardcoded tag                                     | Docker Image uses correct tag and is automated                      |
|          _Documentation_  | No Documentation exists        | Very weak documentation                                       | Documentation missing some elements                                 | All Criteria Met                                                    |
| _Short-Answer Questions_  | No Questions Attempted         | Minimal or incorrect answers                                  | Mostly well thought through answers but may be missing some points  | Clear and succinct answers that demonstrate understanding of topic  |

## Time Expectations

This lab will take approximately ~10-20 hours. Most of the time will be spent configuring `kustomize` and reviewing the `istio` processes.

---

## Helpful Tips

### How to approach this lab

We have done our best to organize this lab in a top-down fashion to best direct your order of operations.

### Understanding the Cloud Landscape

Consider the following visualization of the different AWS services and how the commands described in [Lab Setup](#lab-setup).

```mermaid
flowchart TB
subgraph Userland [ ]
User(User)
Developer(Developer)
end
    subgraph AWS [AWS]
        subgraph Account [Account]
            subgraph ECR [Elastic Container Registery]
                subgraph repo [Container Repo]
                    i1(image tag:4f925d7)
                    i2(image tag:29a727c):::fa
                end
            end
            subgraph k8s [Elastic Kubernetes Service]
                subgraph subgraph_padding1 [ ]
                    subgraph cn [Namespace: your-name-here]
                        direction TB
                        subgraph subgraph_padding2 [ ]
                        NPS2(ClusterIP: lab-prediction-service):::nodes
                        subgraph PD [Python Deployment]
                            direction TB
                            IC1(Init Container: verify-redis-dns)
                            IC2(Init Container: verify-redis-ready)
                            FA(FastAPI Container):::fa

                            IC1 --> IC2 --> FA
                        end
                        NPS1(ClusterIP: redis-service):::nodes
                        RD(Redis Deployment)

                        NPS1 <-->|Port 6379| PD
                        NPS1 <-->|Port 6379| RD
                        NPS2 <-->|Port 8000| PD

                    end
                end
            end
            i2 -.- FA
        end
    end
end

User <----> NPS2

Developer -.->|aws sts get-caller-identity --profile ucberkeley-sso | AWS
Developer -.->|aws sts get-caller-identity --profile ucberkeley-student | Account
Developer -.->|"aws ecr get-login-password --region us-west-2 --profile ucberkeley-student | docker login --username AWS --password-stdin 650251712107.dkr.ecr.us-west-2.amazonaws.com"| ECR
Developer -.->|aws eks update-kubeconfig --name datasci255-eks --profile ucberkeley-student | k8s
Developer -->|docker push| repo

classDef nodes fill:#68A063
classDef subgraph_padding fill:none,stroke:none
classDef inits fill:#cc9ef0
classDef fa fill:#00b485

style cn fill:#B6D0E2;
style RD fill:#e6584e;
style PD fill:#FFD43B;
style k8s fill:#b77af4;
style AWS fill:#00aaff;
style Account fill:#ffbf14;
style ECR fill:#cccccc;
style repo fill:#e7e7e7;
style Userland fill:#ffffff,stroke:none;

class subgraph_padding1,subgraph_padding2 subgraph_padding
class IC1,IC2 inits

```

### Useful Commands

#### Hitting `/bulk-predict` API endpoint

```bash
NAMESPACE=winegarj
curl -X 'POST' "https://${NAMESPACE}.mids255.com/lab/bulk-predict" -L -H 'Content-Type: application/json' -d '{"houses": [{ "MedInc": 8.3252, "HouseAge": 42, "AveRooms": 6.98, "AveBedrms": 1.02, "Population": 322, "AveOccup": 2.55, "Latitude": 37.88, "Longitude": -122.23 }]}'
```

#### Using non-`latest` tags for production deployment

Consider the following bash code-snippet for your `build-push.sh` script. examine each line and see if you can make sense of what we are doing.

```bash
# The export is important so that is available to a subcommand such as the one called by yq
export TAG=$(some way to generate hash/strings)
yq -i '.images[].newTag = env(TAG)' .k8s/overlays/prod/kustomization.yaml
```

#### Generate and apply kustomize files

```bash
kubectl kustomize .k8s/overlays/dev
kubectl apply -k .k8s/overlays/dev
```

#### Various `Istio`/`External-DNS` lookups

```bash
kubectl --namespace externaldns logs -l "app.kubernetes.io/name=external-dns,app.kubernetes.io/instance=external-dns"
kubectl --namespace istio-ingress get gateways ${NAMESPACE}-gateway
```

#### Miscellaneous commands

```bash
# Image prefix is a DNS-compliant version of your berkeley email address
# DNS does not allow for _ or .
# Change _ or . to - if you want to manually write IMAGE_PREFIX
# Example: winegarj@berkeley.edu -> winegarj
# Example: test_123.4@berkeley.edu -> test-123-4
IMAGE_PREFIX=winegarj

# FQDN = Fully-Qualified Domain Name
IMAGE_NAME=lab
ECR_DOMAIN=650251712107.dkr.ecr.us-west-2.amazonaws.com
IMAGE_FQDN="${ECR_DOMAIN}/${IMAGE_PREFIX}/${IMAGE_NAME}"
IMAGE_TAG=1234

aws ecr get-login-password --region us-west-2 --profile ucberkeley-student | docker login --username AWS --password-stdin 650251712107.dkr.ecr.us-west-2.amazonaws.com

docker tag ${IMAGE_NAME} ${IMAGE_FQDN}:${IMAGE_TAG}
docker push ${IMAGE_FQDN}:${IMAGE_TAG}
docker pull ${IMAGE_FQDN}:${IMAGE_TAG}
```

### Developing on Apple Silicon

Even though we are building our codebase as docker images, it is important that the images align in their underlying architecture of the machine it will be running on. Images that are built _on_ an Apple Silicon device will have their CPU architecture designed _for_ Apple Silicon. The kubernetes cluster that we are using in AWS _is not_ Apple Silicon architecture. __This means that you will run into issues running your natively built images unless you specify the correct architecture if you are building on a different architecture than what you are deploying on.__ To remedy this, you must specify the architecture in the build command:

```bash
docker build --platform linux/amd64 -t ${IMAGE_NAME}:${TAG} .
```

As noted previously, you may want to consider creating a build-push script which will simplify your life so that it will automatically apply these features to your process (hint: this could be integrated into some automatic CI/CD build pipeline in your future work)

### Troubleshooting AWS Issues

| Symptom | Likely Cause | Solution |
|---------|--------------|----------|
| `AccessDenied` or `ExpiredToken` | AWS session expired | Run `aws sso login --profile ucberkeley-sso` |
| `unauthorized: authentication required` when pushing | ECR login expired (12hr limit) | Re-run the `aws ecr get-login-password...` command |
| `exec format error` in pod logs | Image built for wrong architecture | Rebuild with `--platform linux/amd64` |
| `ImagePullBackOff` in EKS | Wrong ECR path or image doesn't exist | Verify image path with `aws ecr describe-images...` |
| `no matches for kind "VirtualService"` | Using wrong kubectl context | Run `kubectl config use-context arn:aws:eks:...` |
| API not accessible at `namespace.mids255.com` | VirtualService misconfigured | Check gateway name and host; verify with `kubectl get vs -n $NAMESPACE` |
| 503 Service Unavailable | Pods not ready or service selector mismatch | Check `kubectl get pods -n $NAMESPACE` and service selectors |
| DNS not resolving | External-DNS hasn't picked up changes | Check external-dns logs; wait a few minutes for propagation |

### Verifying Your Deployment

Use these commands to verify each stage of your deployment:

```bash
# Verify you're in the right context
kubectl config current-context

# Check if your namespace exists
kubectl get namespace $NAMESPACE

# Verify pods are running
kubectl get pods -n $NAMESPACE

# Check pod logs if something is wrong
kubectl logs -n $NAMESPACE <pod-name>

# Verify services exist
kubectl get svc -n $NAMESPACE

# Verify VirtualService is created (EKS only)
kubectl get virtualservice -n $NAMESPACE

# Check external-dns logs for your hostname
kubectl logs -n externaldns -l app.kubernetes.io/name=external-dns | grep $NAMESPACE

# Test your endpoint (after DNS propagates)
curl -v https://$NAMESPACE.mids255.com/lab/health
```

## Understanding Kustomize

`Kustomize` is a tool designed to simplify the process of deploying your application to different environments (ex. development, local, production, QA, etc.).
It allows you to create a `base` set of Kubernetes YAML files and then customize them for different environments using a declarative approach.

You use `kustomize` by applying `overlays` to patch over portions of your `base` YAMLs.

`Kustomize` is so useful that it is natively built into `kubectl` through the argument of `kubectl -k`

Check out [this documentation for more details about how to use kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/).

Here is a review that might be useful when trying to understand how `kustomize` works. We do not recommend installing `kustomize` as they outline since `kustomize` is included within `kubectl`. <https://www.densify.com/kubernetes-tools/kustomize/>

### Why Different Environments Need Different Configurations

In Lab 3, you deployed everything to a single namespace (`w255`) on your local Minikube cluster. In a cloud environment with multiple students, everyone can't use the same namespace—you'd overwrite each other's deployments.

| Environment | Namespace | Why |
|-------------|-----------|-----|
| __Local (dev)__ | `w255` | Same as Lab 3; you're the only one using your Minikube |
| __Cloud (prod)__ | Your personal namespace (e.g., `winegarj`) | Isolates your deployment from other students on the shared EKS cluster |

Additionally, cloud deployments require resources that don't exist locally:

- __VirtualService__: Routes external traffic through Istio (not needed in Minikube where you use LoadBalancer + tunnel)
- __HorizontalPodAutoscaler__: Scales pods based on load (useful in cloud, unnecessary locally)
- __ECR Image References__: Local uses `imagePullPolicy: IfNotPresent` with local images; cloud pulls from ECR

Kustomize lets you maintain one set of base configurations while customizing these differences per environment.

### How the Provided Directory Structure Works

```text
.k8s/
├── base/                      # Shared resources (deployments, services)
│   ├── kustomization.yaml     # Lists which resources are in the base
│   ├── deployment-lab4.yaml   # API deployment definition
│   ├── deployment-redis.yaml  # Redis deployment definition
│   ├── service-lab4.yaml      # API service definition
│   └── service-redis.yaml     # Redis service definition
│
└── overlays/
    ├── dev/                   # Minikube-specific customizations
    │   ├── kustomization.yaml # References base + applies patches
    │   ├── namespace.yaml     # Creates the local namespace
    │   └── service-lab4-lb.yaml  # Patches service to be LoadBalancer type
    │
    └── prod/                  # EKS-specific customizations
        ├── kustomization.yaml # References base + sets image registry
        ├── virtual-service.yaml  # Istio routing (EKS only)
        └── hpa-api.yaml       # Horizontal Pod Autoscaler (EKS only)
```

### How Kustomize Patching Works

Kustomize uses a __layered approach__:

1. __Base layer__: Contains your core Kubernetes resources (deployments, services)
2. __Overlay layer__: Contains environment-specific modifications that get merged with the base

When you run `kubectl apply -k .k8s/overlays/dev`, Kustomize:

1. Reads all resources from `base/`
2. Applies any patches defined in the overlay's `kustomization.yaml`
3. Adds any additional resources listed in the overlay (like `namespace.yaml`)
4. Outputs the final, merged YAML and applies it to your cluster

Key `kustomization.yaml` directives you'll encounter:

- `resources`: List of YAML files or directories to include
- `namespace`: Overrides the namespace for all resources
- `patches`: Partial YAML files that modify specific fields in base resources
- `images`: Rewrites image names/tags (useful for pointing to ECR in prod)

> [!TIP]
> Use `kubectl kustomize .k8s/overlays/dev` (without `apply`) to preview the merged output without deploying. This helps you understand what Kustomize will generate.

## Understanding VirtualService and Traffic Flow

In Minikube (Lab 3), you accessed your API using `minikube tunnel` or `kubectl port-forward`, which exposed your LoadBalancer service directly. In AWS EKS, traffic flows through several layers before reaching your pods.

### How Traffic Reaches Your API in EKS

```mermaid
flowchart LR
    User[User Browser]
    DNS[DNS: namespace.mids255.com]
    ALB[AWS Application Load Balancer]
    IG[Istio Gateway]
    VS[VirtualService]
    SVC[Your Service]
    POD[Your Pods]

    User -->|1. HTTPS request| DNS
    DNS -->|2. Resolves to| ALB
    ALB -->|3. TLS termination| IG
    IG -->|4. Routes based on host| VS
    VS -->|5. Matches path /lab/*| SVC
    SVC -->|6. Load balances| POD
```

### What Each Component Does

| Component | Managed By | Purpose |
|-----------|-----------|---------|
| DNS (`namespace.mids255.com`) | external-dns (automatic) | Maps your hostname to the load balancer |
| Application Load Balancer | AWS (automatic) | Handles HTTPS/TLS, routes to Istio |
| Istio Gateway | Course infrastructure | Accepts traffic for `*.mids255.com` |
| VirtualService | __You__ | Routes requests to your service based on host and path |
| Service | __You__ | Selects pods and load balances traffic |
| Pods | __You__ | Run your actual application |

### Why VirtualService Matters

The VirtualService is the bridge between the shared course infrastructure and your personal deployment. It tells Istio: "When a request comes in for `myname.mids255.com` with path `/lab/*`, send it to my service."

Key fields in a VirtualService:

- `hosts`: Which hostname(s) this VirtualService handles
- `gateways`: Which Istio gateway to receive traffic from
- `http.match`: Rules for matching requests (e.g., by URI prefix)
- `http.route.destination`: Where to send matched traffic (your service name and port)

> [!NOTE]
> The gateway for this course follows the naming pattern `istio-ingress/{namespace}-gateway`. The gateway is created automatically when you deploy to your namespace.

## Reviewing in AWS Portal

You can login to AWS with your Berkeley email and connect to the DATASCI 255 AWS account. This will enable you to look at various objects in the cluster and in the cloud.

- Login to AWS using your Berkeley Credentials
  - <https://ucberkeley.awsapps.com/start/>
- You should see an account called `ischool-datasci-255`
  - You should be able to click into the account and see at least the following role
    - `iSchool-DataSci-Students`
  - Clicking on this role will log you into the AWS account with the ability to assume your student role
    - Documentation on how to assume a role is [here]<https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-console.html>
    - Your student role is `datasci255-user-${NAMESPACE}`

## Authenticating to AWS with the CLI

### Before Starting

The following environmental variables might be useful. The most critical one to review is `EMAIL_PREFIX`. This will be based on your email and be a DNS normalized value.

- Change `_` or `.` to `-`.
  - `winegarj@berkeley.edu` -> `winegarj`
  - `test_123.4@berkeley.edu` -> `test-123-4`

```{bash}
export AWS_ACCOUNT_ID="650251712107"
export AWS_REGION="us-west-2"
export EMAIL_PREFIX="REPLACE_ME_WITH_EMAIL_PREFIX"
export ECR_URL="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
export ECR_BASE_REGISTRY_URL=${ECR_URL}/${EMAIL_PREFIX}
```

### Configuring SSO

We want to configure our AWS CLI to leverage our UC Berkeley credentials. This enforces MFA and a baseline of security, also it means that we do not have to share credentials to all students.

1. `aws configure sso --profile ucberkeley-sso`
      1. SSO Session Name: `ucb`
      2. SSO start URL: `https://ucberkeley.awsapps.com/start/#/`
      3. SSO region: `us-west-2`
      4. SSO registration scopes: just press enter the default `sso:account:access` is correct
2. You should be redirected to a website, if not you might need to copy it and browse to the location.
   1. Approve/Allow access
3. In the Role List select `iSchool-DataSci-Students`
4. Default client region `us-west-2`
5. CLI default output format: `json`
6. Test access with the following command: `aws sts get-caller-identity --profile ucberkeley-sso`
7. You should see something like the following if authentication is working

```{json}
{
  "UserId": "AROAZOZQFWZV4QEVHNCSA:winegarj@berkeley.edu",
  "Account": "650251712107",
  "Arn": "arn:aws:sts::650251712107:assumed-role/AWSReservedSSO_iSchool-DataSci-Students_e1900aee8a20e5be/winegarj@berkeley.edu"
}
```

### Using the SSO profile to Assume a student specifc role

AWS has a concept called Role Assumption. A user is conditionally allowed to assume other roles based on their access. This provides access to other resources, effectively a way of priviledge escalation in a controlled way.

Due to how UC Berkeley AWS accounts are configured you will need to assume a role which is specific to your user. This will leverage the EMAIL_PREFIX referenced previously in this document.

- Change `_` or `.` to `-`.
  - `winegarj@berkeley.edu` -> `winegarj`
  - `test_123.4@berkeley.edu` -> `test-123-4`

 1. Inject role assumption information into the file `~/.aws/config` file
    1. Command to inject is below, if manually editing just copy the [profile] section into the file ignoring the `HEREDOC` lines

```{bash}
cat << HEREDOC >> ~/.aws/config

[profile ucberkeley-student]
role_arn = arn:aws:iam::650251712107:role/datasci255-user-REPLACEWITHEMAILPREFIX
region = us-west-2
source_profile = ucberkeley-sso
role_session_name = assume_student_role

HEREDOC
```

Take note that the profile we injected was called `ucberkeley-student` which was based on a source profile of `ucberkeley-sso`. We will want to use the `ucberkeley-student` profile for all of our interactions in the class.

Test the role assumption with the following: `aws sts get-caller-identity --profile ucberkeley-student`

You should see something roughly similar to below:

```{json}
{
  "UserId": "AROAZOZQFWZV2YCJOB3MJ:assume_student_role",
  "Account": "650251712107",
  "Arn": "arn:aws:sts::650251712107:assumed-role/datasci255-user-winegarj/assume_student_role"
}
```

### Using the student specific role by default

You can tell the AWS CLI to use a given profile by default by creating an environment variable

```{bash}
export AWS_PROFILE=ucberkeley-student
```

Feel free to place this in your .zshrc, .bashrc, or whatever rc/profile script makes sense for your computers configuration. Otherwise you can create the environmental variable when needed, or you can pass `--profile ucberkeley-student` to any AWS CLI commands such as `aws sts get-caller-identity --profile ucberkeley-student`

### Session Expiration and Login

By default the SSO sessions last for 12 hours. We will need to login again at that point. To relog into your SSO session you can run the following command which will open a browser and allow you to authenticate again.

`aws sso login --profile ucberkeley-sso`
