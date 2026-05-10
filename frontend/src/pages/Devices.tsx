import { useQuery } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Plus, Trash2, ChevronRight } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

export function Devices() {
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({ ip_address: '', hostname: '', vendor: 'cisco' })
  const devicesQuery = useQuery({
    queryKey: ['devices'],
    queryFn: () => apiClient.get('/devices').then(r => r.data),
    refetchInterval: 5000,
  })

  const handleCreate = async () => {
    try {
      await apiClient.post('/devices', formData)
      devicesQuery.refetch()
      setFormData({ ip_address: '', hostname: '', vendor: 'cisco' })
      setShowForm(false)
    } catch (err) {
      alert('Failed to create device')
    }
  }

  const handleDelete = async (id: string) => {
    if (confirm('Delete device?')) {
      try {
        await apiClient.delete(`/devices/${id}`)
        devicesQuery.refetch()
      } catch (err) {
        alert('Failed to delete device')
      }
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Devices</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg flex items-center gap-2"
        >
          <Plus size={20} /> New Device
        </button>
      </div>

      {showForm && (
        <div className="bg-white border rounded-lg p-6">
          <h2 className="font-bold text-lg mb-4">Create Device</h2>
          <div className="space-y-4">
            <input
              type="text"
              placeholder="IP Address (192.168.1.100)"
              value={formData.ip_address}
              onChange={(e) => setFormData({...formData, ip_address: e.target.value})}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg"
            />
            <input
              type="text"
              placeholder="Hostname"
              value={formData.hostname}
              onChange={(e) => setFormData({...formData, hostname: e.target.value})}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg"
            />
            <select
              value={formData.vendor}
              onChange={(e) => setFormData({...formData, vendor: e.target.value})}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg"
            >
              <option value="cisco">Cisco</option>
              <option value="fortinet">Fortinet</option>
            </select>
            <div className="flex gap-2">
              <button
                onClick={handleCreate}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg"
              >
                Create
              </button>
              <button
                onClick={() => setShowForm(false)}
                className="bg-gray-300 hover:bg-gray-400 text-gray-900 px-4 py-2 rounded-lg"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="bg-white rounded-lg border overflow-hidden">
        {devicesQuery.isLoading ? (
          <p className="p-6 text-gray-600">Loading devices...</p>
        ) : devicesQuery.data?.length === 0 ? (
          <p className="p-6 text-gray-600">No devices yet. Create one to start.</p>
        ) : (
          <table className="w-full">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">IP Address</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Hostname</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Vendor</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Status</th>
                <th className="px-6 py-3 text-right text-sm font-semibold text-gray-900">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {devicesQuery.data?.map((device: any) => (
                <tr key={device.id} className="hover:bg-gray-50">
                  <td className="px-6 py-3 text-sm">
                    <Link to={`/devices/${device.id}`} className="text-blue-600 hover:text-blue-700 font-medium">
                      {device.ip_address}
                    </Link>
                  </td>
                  <td className="px-6 py-3 text-sm text-gray-900">{device.hostname || '-'}</td>
                  <td className="px-6 py-3 text-sm text-gray-900">{device.vendor || '-'}</td>
                  <td className="px-6 py-3 text-sm">
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      device.status === 'discovered' ? 'bg-blue-100 text-blue-800' :
                      device.status === 'reachable' ? 'bg-green-100 text-green-800' :
                      'bg-gray-100 text-gray-800'
                    }`}>
                      {device.status}
                    </span>
                  </td>
                  <td className="px-6 py-3 text-right flex items-center gap-3 justify-end">
                    <Link to={`/devices/${device.id}`} className="text-gray-600 hover:text-gray-900">
                      <ChevronRight size={18} />
                    </Link>
                    <button
                      onClick={() => handleDelete(device.id)}
                      className="text-red-600 hover:text-red-700"
                    >
                      <Trash2 size={18} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
