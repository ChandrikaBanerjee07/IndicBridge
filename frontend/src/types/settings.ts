export type ThemeMode = 'light' | 'dark' | 'system'
export type TranslationQuality = 'fast' | 'balanced' | 'accurate'

export interface AppSettings {
  theme: ThemeMode
  preferredLanguages: string[]
  defaultSourceLanguage: string
  defaultTargetLanguage: string
  translationQuality: TranslationQuality
  notificationsEnabled: boolean
}

export const DEFAULT_SETTINGS: AppSettings = {
  theme: 'system',
  preferredLanguages: ['en', 'hi', 'ta'],
  defaultSourceLanguage: 'en',
  defaultTargetLanguage: 'hi',
  translationQuality: 'balanced',
  notificationsEnabled: true,
}
