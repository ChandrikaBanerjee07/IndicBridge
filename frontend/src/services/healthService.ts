import { apiClient } from './apiClient'
import type { HealthStatus } from '../types/health'

interface HealthResponseDto {
  api: string
  mongodb: string
  translation_engine: string
  models_loaded: number
  cache_size: number
  device: string
}

export async function getHealthStatus(): Promise<HealthStatus> {
  const { data } = await apiClient.get<HealthResponseDto>('/health')
  return {
    api: data.api,
    mongodb: data.mongodb,
    translationEngine: data.translation_engine,
    modelsLoaded: data.models_loaded,
    cacheSize: data.cache_size,
    device: data.device,
  }
}
