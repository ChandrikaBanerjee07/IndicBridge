import { base64ToBlob } from './base64'

export function downloadBlob(filename: string, blob: Blob): void {
  const url = URL.createObjectURL(blob)

  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  URL.revokeObjectURL(url)
}

export function downloadTextFile(filename: string, content: string): void {
  downloadBlob(filename, new Blob([content], { type: 'text/plain;charset=utf-8' }))
}

export function downloadBase64File(filename: string, base64: string, mimeType: string): void {
  downloadBlob(filename, base64ToBlob(base64, mimeType))
}
