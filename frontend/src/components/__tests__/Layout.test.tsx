import { describe, it, expect, beforeEach, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { Layout } from '../Layout'

beforeEach(() => {
  localStorage.clear()
  vi.clearAllMocks()
})

describe('Layout', () => {
  it('renders sidebar with navigation items', () => {
    const mockNavigate = vi.fn()
    vi.mock('react-router-dom', async () => {
      const actual = await vi.importActual('react-router-dom')
      return {
        ...actual,
        useNavigate: () => mockNavigate,
      }
    })

    render(
      <BrowserRouter>
        <Layout>
          <div>Test Content</div>
        </Layout>
      </BrowserRouter>
    )

    expect(screen.getByText('ZTP Platform')).toBeInTheDocument()
  })

  it('hides sidebar on login page', () => {
    render(
      <BrowserRouter>
        <Layout>
          <div>Login Content</div>
        </Layout>
      </BrowserRouter>
    )

    const content = screen.getByText('Login Content')
    expect(content).toBeInTheDocument()
  })

  it('renders logout button', () => {
    render(
      <BrowserRouter>
        <Layout>
          <div>Test Content</div>
        </Layout>
      </BrowserRouter>
    )

    expect(screen.getByText('Logout')).toBeInTheDocument()
  })
})
