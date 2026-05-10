import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import apiClient from '../api/client'
import { Zap, Layers, FileText, Clock } from 'lucide-react'

export function Dashboard() {
  const [devices, setDevices] = useState<any[]>([])
  const [jobs, setJobs] = useState<any[]>([])
  const [templates, setTemplates] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const loadData = async () => {
      try {
        console.log('Loading dashboard data...')
        const [devRes, jobRes, temRes] = await Promise.all([
          apiClient.get('/devices'),
          apiClient.get('/jobs'),
          apiClient.get('/templates'),
        ])
        console.log('Devices:', devRes.data)
        console.log('Jobs:', jobRes.data)
        console.log('Templates:', temRes.data)
        setDevices(devRes.data || [])
        setJobs(jobRes.data || [])
        setTemplates(temRes.data || [])
        setLoading(false)
      } catch (err: any) {
        console.error('Error loading dashboard:', err)
        setError(err.message || 'Failed to load dashboard')
        setLoading(false)
      }
    }
    loadData()
  }, [])

  const cards = [
    {
      title: 'Devices',
      value: devices.length,
      icon: Zap,
      color: 'blue',
      link: '/devices',
    },
    {
      title: 'Templates',
      value: templates.length,
      icon: Layers,
      color: 'green',
      link: '/templates',
    },
    {
      title: 'Jobs',
      value: jobs.length,
      icon: FileText,
      color: 'purple',
      link: '/jobs',
    },
    {
      title: 'Recent Jobs',
      value: jobs.slice(0, 5).length,
      icon: Clock,
      color: 'orange',
      link: '/jobs',
    },
  ]

  if (error) {
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-bold text-red-600">Error Loading Dashboard</h1>
        <p className="text-red-600">{error}</p>
        <button onClick={() => window.location.reload()} className="px-4 py-2 bg-blue-600 text-white rounded">
          Reload Page
        </button>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="space-y-4">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Loading...</p>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Welcome to Zero-Touch Provisioning Platform</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {cards.map((card, idx) => {
          const Icon = card.icon
          const colorClasses = {
            blue: 'bg-blue-50 border-blue-200',
            green: 'bg-green-50 border-green-200',
            purple: 'bg-purple-50 border-purple-200',
            orange: 'bg-orange-50 border-orange-200',
          }
          const iconClasses = {
            blue: 'text-blue-600',
            green: 'text-green-600',
            purple: 'text-purple-600',
            orange: 'text-orange-600',
          }

          return (
            <Link
              key={idx}
              to={card.link}
              className={`${colorClasses[card.color as keyof typeof colorClasses]} border rounded-lg p-6 hover:shadow-lg transition`}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-600 text-sm">{card.title}</p>
                  <p className="text-3xl font-bold text-gray-900">{card.value}</p>
                </div>
                <Icon className={`${iconClasses[card.color as keyof typeof iconClasses]}`} size={40} />
              </div>
            </Link>
          )
        })}
      </div>

      <div className="bg-white rounded-lg border p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Recent Jobs</h2>
        {jobs.length === 0 ? (
          <p className="text-gray-600">No jobs yet. Create a device and apply a template to start provisioning.</p>
        ) : (
          <div className="space-y-2">
            {jobs.slice(0, 5).map((job: any) => (
              <div key={job.id} className="flex items-center justify-between p-3 bg-gray-50 rounded">
                <div>
                  <p className="font-medium text-gray-900">{job.device_id}</p>
                  <p className="text-sm text-gray-600">{job.status}</p>
                </div>
                <span className={`px-3 py-1 rounded text-sm font-medium ${
                  job.status === 'success' ? 'bg-green-100 text-green-800' :
                  job.status === 'failed' ? 'bg-red-100 text-red-800' :
                  'bg-yellow-100 text-yellow-800'
                }`}>
                  {job.status}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
