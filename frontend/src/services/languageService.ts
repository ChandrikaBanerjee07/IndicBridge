import { apiClient } from './apiClient'
import type { Language } from '../types/language'

interface LanguageResponseDto {
  code: string
  display_name: string
  native_name: string
}

export async function getSupportedLanguages(): Promise<Language[]> {
  const { data } = await apiClient.get<LanguageResponseDto[]>('/languages')
  return data.map((dto) => ({
    code: dto.code,
    displayName: dto.display_name,
    nativeName: dto.native_name,
  }))
}
