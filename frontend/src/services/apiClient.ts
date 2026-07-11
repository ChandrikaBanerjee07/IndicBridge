import axios, { AxiosError } from 'axios'
import { env } from '../config/env'

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

interface ErrorBody {
  detail?: string | Array<{ msg?: string }>
}

export const apiClient = axios.create({
  baseURL: env.apiBaseUrl,
  headers: { 'Content-Type': 'application/json' },
  // Cold model loads (first request per direction) can take several
  // seconds on CPU; a generous timeout avoids false "network failure" toasts.
  timeout: 120_000,
})

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ErrorBody>) => {
    const status = error.response?.status ?? 0
    const detail = error.response?.data?.detail
    let message = error.message

    if (typeof detail === 'string') {
      message = detail
    } else if (Array.isArray(detail)) {
      const messages = detail.map((item) => item.msg).filter((msg): msg is string => Boolean(msg))
      if (messages.length > 0) message = messages.join('; ')
    } else if (status === 0) {
      message = 'Unable to reach the IndicBridge API. Is the backend running?'
    }

    return Promise.reject(new ApiError(message, status))
  },
)
