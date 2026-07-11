import { base64ToBlob } from './base64'

export function base64ToBlobUrl(base64: string, mimeType: string): string {
  return URL.createObjectURL(base64ToBlob(base64, mimeType))
}
