#!/bin/bash

# Create backend structure
mkdir -p backend/{app/{api,core,services,models,schemas,utils},tests/{unit,integration},logs}
mkdir -p backend/app/api/{v1/endpoints}
mkdir -p backend/app/services/{intent_parser,workflow_generator,agentic_engine}

# Create frontend structure
mkdir -p frontend/{src/{components,pages,services,hooks,types,utils},public,tests}
mkdir -p frontend/src/components/{chat,gallery,workflow}

# Create shared resources
mkdir -p docker
mkdir -p docs
mkdir -p scripts

# Create phase markers
mkdir -p phases/{phase1,phase2,phase3}

echo "Project structure created successfully!"
