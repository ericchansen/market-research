@description('Base name for all resources')
param baseName string = 'market-research'

@description('Azure region for resources')
param location string = resourceGroup().location

@description('OpenAI model to deploy')
param modelName string = 'gpt-4o'

@description('Model deployment capacity (TPM in thousands)')
param modelCapacity int = 10

// --- Azure AI Foundry Account ---
resource aiAccount 'Microsoft.CognitiveServices/accounts@2024-10-01' = {
  name: '${baseName}-ai'
  location: location
  kind: 'AIServices'
  sku: { name: 'S0' }
  properties: {
    customSubDomainName: '${baseName}-ai'
    publicNetworkAccess: 'Enabled'
  }
}

// --- OpenAI Model Deployment ---
resource modelDeployment 'Microsoft.CognitiveServices/accounts/deployments@2024-10-01' = {
  parent: aiAccount
  name: modelName
  sku: {
    name: 'GlobalStandard'
    capacity: modelCapacity
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: modelName
      version: '2024-08-06'
    }
  }
}

// --- Bing Grounding Resource ---
resource bingSearch 'Microsoft.Bing/accounts@2020-06-10' = {
  name: '${baseName}-bing'
  location: 'global'
  sku: { name: 'S1' }
  kind: 'Bing.Grounding.v2'
}

// --- Azure Container Registry ---
resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' = {
  name: replace('${baseName}acr', '-', '')
  location: location
  sku: { name: 'Basic' }
  properties: {
    adminUserEnabled: false
  }
}

// --- Outputs ---
output aiAccountEndpoint string = aiAccount.properties.endpoint
output aiAccountName string = aiAccount.name
output bingSearchName string = bingSearch.name
output acrLoginServer string = acr.properties.loginServer
output modelDeploymentName string = modelDeployment.name
