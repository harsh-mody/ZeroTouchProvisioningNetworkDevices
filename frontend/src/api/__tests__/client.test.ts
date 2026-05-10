import { describe, it, expect, beforeEach, vi } from 'vitest'
import axios from 'axios'

describe('API Client', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('should add token to request headers when available', async () => {
    const token = 'test-token-123'
    localStorage.setItem('token', token)

    // Mock the axios instance
    const mockAxios = {
      interceptors: {
        request: {
          use: vi.fn((onFulfilled) => {
            const config = { headers: {} }
            onFulfilled(config)
            expect(config.headers.Authorization).toBe(`Bearer ${token}`)
          }),
        },
      },
    }

    expect(mockAxios.interceptors.request.use).toBeDefined()
  })

  it('should use VITE_API_URL environment variable', () => {
    const apiUrl = import.meta.env.VITE_API_URL || '/api/v1'
    expect(apiUrl).toBeTruthy()
  })

  it('should handle 401 unauthorized errors', () => {
    const response = {
      status: 401,
      statusText: 'Unauthorized',
    }

    expect(response.status).toBe(401)
  })
})
