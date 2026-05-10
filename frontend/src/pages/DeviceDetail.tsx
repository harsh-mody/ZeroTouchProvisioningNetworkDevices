import { useQuery } from '@tanstack/react-query'
import { useParams, useNavigate } from 'react-router-dom'
import apiClient from '../api/client'
import { ArrowLeft, AlertCircle, CheckCircle } from 'lucide-react'
import { useState } from 'react'

export function DeviceDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [showTemplateModal, setShowTemplateModal] = useState(false)
  const [selectedTemplate, setSelectedTemplate] = useState('')
  const [templateParams, setTemplateParams] = useState<Record<string, string>>({})
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const deviceQuery = useQuery({
    queryKey: ['device', id],
    queryFn: () => apiClient.get(`/devices/${id}`).then(r => r.data),
  })

  const templatesQuery = useQuery({
    queryKey: ['templates'],
    queryFn: () => apiClient.get('/templates').then(r => r.data),
  })

  const device = deviceQuery.data
  const templates = templatesQuery.data || []
  const selectedTemplateData = templates.find((t: any) => t.id === selectedTemplate)

  const handleApplyTemplate = async () => {
    if (!selectedTemplate) {
      setError('Please select a template')
      return
    }

    setLoading(true)
    setError('')

    try {
      await apiClient.post(`/devices/${id}/jobs`, {
        template_id: selectedTemplate,
        parameters: templateParams,
      })
      navigate('/jobs')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to apply template')
    } finally {
      setLoading(false)
    }
  }

  if (deviceQuery.isLoading) {
    return <p className="text-gray-600">Loading device...</p>
  }

  if (!device) {
    return <p className="text-gray-600">Device not found</p>
  }

  const deviceVendorColor: Record<string, string> = {
    cisco: 'bg-blue-100 text-blue-800',
    fortinet: 'bg-red-100 text-red-800',
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4 mb-6">
        <button
          onClick={() => navigate('/devices')}
          className="text-gray-600 hover:text-gray-900 transition"
        >
          <ArrowLeft size={24} />
        </button>
        <h1 className="text-3xl font-bold text-gray-900">{device.hostname || device.ip_address}</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg border p-6">
          <p className="text-sm text-gray-600 font-semibold mb-2">IP Address</p>
          <p className="text-lg font-mono text-gray-900">{device.ip_address}</p>
        </div>

        <div className="bg-white rounded-lg border p-6">
          <p className="text-sm text-gray-600 font-semibold mb-2">Hostname</p>
          <p className="text-lg text-gray-900">{device.hostname || '-'}</p>
        </div>

        <div className="bg-white rounded-lg border p-6">
          <p className="text-sm text-gray-600 font-semibold mb-2">Vendor</p>
          <p className={`text-sm font-medium px-2 py-1 rounded inline-block ${deviceVendorColor[device.vendor] || 'bg-gray-100'}`}>
            {device.vendor}
          </p>
        </div>

        <div className="bg-white rounded-lg border p-6">
          <p className="text-sm text-gray-600 font-semibold mb-2">Status</p>
          <div className="flex items-center gap-2">
            {device.status === 'reachable' ? (
              <CheckCircle className="text-green-600" size={20} />
            ) : (
              <AlertCircle className="text-yellow-600" size={20} />
            )}
            <span className="text-gray-900 capitalize">{device.status}</span>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg border p-6">
        <p className="text-sm text-gray-600 font-semibold mb-2">Last Seen</p>
        <p className="text-gray-900">{new Date(device.last_seen_at).toLocaleString()}</p>
      </div>

      {device.model && (
        <div className="bg-white rounded-lg border p-6">
          <p className="text-sm text-gray-600 font-semibold mb-2">Model</p>
          <p className="text-gray-900">{device.model}</p>
        </div>
      )}

      <button
        onClick={() => setShowTemplateModal(true)}
        disabled={device.status !== 'reachable'}
        className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-6 py-3 rounded-lg font-medium transition"
      >
        Apply Configuration Template
      </button>

      {showTemplateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Apply Template</h2>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Template</label>
                <select
                  value={selectedTemplate}
                  onChange={(e) => {
                    setSelectedTemplate(e.target.value)
                    setTemplateParams({})
                  }}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg"
                >
                  <option value="">Select a template...</option>
                  {templates
                    .filter((t: any) => t.vendor === device.vendor)
                    .map((t: any) => (
                      <option key={t.id} value={t.id}>
                        {t.name}
                      </option>
                    ))}
                </select>
              </div>

              {selectedTemplateData?.parameters_schema?.required && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-3">Parameters</label>
                  <div className="space-y-3">
                    {selectedTemplateData.parameters_schema.required.map((param: string) => (
                      <div key={param}>
                        <label className="block text-sm text-gray-600 mb-1 capitalize">
                          {param.replace(/_/g, ' ')}
                        </label>
                        <input
                          type="text"
                          value={templateParams[param] || ''}
                          onChange={(e) =>
                            setTemplateParams({ ...templateParams, [param]: e.target.value })
                          }
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg"
                          placeholder={`Enter ${param}`}
                        />
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {error && (
                <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
                  {error}
                </div>
              )}

              <div className="flex gap-3 justify-end">
                <button
                  onClick={() => {
                    setShowTemplateModal(false)
                    setError('')
                  }}
                  className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  onClick={handleApplyTemplate}
                  disabled={loading}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white rounded-lg"
                >
                  {loading ? 'Applying...' : 'Apply Template'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
