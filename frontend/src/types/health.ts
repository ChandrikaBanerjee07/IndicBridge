export interface HealthStatus {
  api: string
  mongodb: string
  translationEngine: string
  modelsLoaded: number
  cacheSize: number
  device: string
}
