import React, { useState } from 'react';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

const DashboardPage = () => {
  const [timeRange, setTimeRange] = useState('7d');
  const [selectedModel, setSelectedModel] = useState('all');
  
  // Mock data for charts
  const requestData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        label: 'API Requests',
        data: [1250, 1460, 1320, 1590, 1820, 1450, 1680],
        borderColor: '#1d4ed8',
        backgroundColor: 'rgba(29, 78, 216, 0.1)',
        fill: true,
        tension: 0.4
      }
    ]
  };
  
  const latencyData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        label: 'Avg Latency (ms)',
        data: [245, 256, 278, 253, 240, 267, 255],
        borderColor: '#059669',
        backgroundColor: 'rgba(5, 150, 105, 0.1)',
        fill: true,
        tension: 0.4
      },
      {
        label: 'P95 Latency (ms)',
        data: [420, 435, 455, 428, 415, 442, 430],
        borderColor: '#d97706',
        backgroundColor: 'rgba(217, 119, 6, 0.1)',
        fill: true,
        tension: 0.4
      }
    ]
  };
  
  const modalityUsageData = {
    labels: ['Text', 'Image', 'Audio', 'Video', 'Multimodal'],
    datasets: [
      {
        label: 'Requests by Modality',
        data: [45, 25, 15, 10, 5],
        backgroundColor: [
          'rgba(29, 78, 216, 0.7)',   // Blue for Text
          'rgba(5, 150, 105, 0.7)',    // Green for Image
          'rgba(124, 58, 237, 0.7)',   // Purple for Audio
          'rgba(217, 119, 6, 0.7)',    // Orange for Video
          'rgba(220, 38, 38, 0.7)'     // Red for Multimodal
        ],
        borderWidth: 1
      }
    ]
  };
  
  const modelPerformanceData = {
    labels: ['samsung-text-001', 'samsung-text-002', 'samsung-vision-001', 'samsung-speech-001', 'samsung-video-001'],
    datasets: [
      {
        label: 'Avg Latency (ms)',
        data: [187, 245, 312, 156, 378],
        backgroundColor: 'rgba(29, 78, 216, 0.7)'
      }
    ]
  };
  
  const resourceUsageData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        label: 'CPU Usage (%)',
        data: [42, 45, 48, 46, 43, 47, 45],
        borderColor: '#1d4ed8',
        backgroundColor: 'rgba(29, 78, 216, 0.1)',
        fill: true,
        tension: 0.4,
        yAxisID: 'y'
      },
      {
        label: 'Memory Usage (GB)',
        data: [8.2, 8.5, 8.7, 8.4, 8.3, 8.6, 8.5],
        borderColor: '#059669',
        backgroundColor: 'rgba(5, 150, 105, 0.1)',
        fill: true,
        tension: 0.4,
        yAxisID: 'y1'
      },
      {
        label: 'GPU Usage (%)',
        data: [76, 78, 82, 79, 75, 80, 78],
        borderColor: '#d97706',
        backgroundColor: 'rgba(217, 119, 6, 0.1)',
        fill: true,
        tension: 0.4,
        yAxisID: 'y'
      }
    ]
  };
  
  // Chart options
  const lineChartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      tooltip: {
        mode: 'index',
        intersect: false,
      }
    },
    hover: {
      mode: 'nearest',
      intersect: true
    },
    scales: {
      x: {
        display: true,
        title: {
          display: true,
          text: 'Day'
        }
      },
      y: {
        display: true,
        title: {
          display: true,
          text: 'Value'
        },
        suggestedMin: 0
      }
    }
  };
  
  const resourceChartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      tooltip: {
        mode: 'index',
        intersect: false,
      }
    },
    hover: {
      mode: 'nearest',
      intersect: true
    },
    scales: {
      x: {
        display: true,
        title: {
          display: true,
          text: 'Day'
        }
      },
      y: {
        type: 'linear',
        display: true,
        position: 'left',
        title: {
          display: true,
          text: 'Percentage'
        },
        suggestedMin: 0,
        suggestedMax: 100
      },
      y1: {
        type: 'linear',
        display: true,
        position: 'right',
        title: {
          display: true,
          text: 'Memory (GB)'
        },
        grid: {
          drawOnChartArea: false,
        },
        suggestedMin: 0
      }
    }
  };
  
  const barChartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      tooltip: {
        mode: 'index',
        intersect: false,
      }
    },
    scales: {
      x: {
        display: true,
      },
      y: {
        display: true,
        title: {
          display: true,
          text: 'Latency (ms)'
        },
        suggestedMin: 0
      }
    }
  };
  
  const doughnutChartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'right',
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            const label = context.label || '';
            const value = context.raw || 0;
            const total = context.dataset.data.reduce((acc, data) => acc + data, 0);
            const percentage = Math.round((value / total) * 100);
            return `${label}: ${percentage}%`;
          }
        }
      }
    },
    cutout: '70%'
  };
  
  // Mock system stats
  const systemStats = {
    uptime: '7d 12h 45m',
    totalRequests: '9,570',
    successRate: '99.7%',
    avgLatency: '256ms',
    activeModels: '5',
    errorRate: '0.3%'
  };
  
  // Mock recent errors
  const recentErrors = [
    { id: 1, timestamp: '2023-07-10 14:23:45', endpoint: '/api/v1/image/classify', error: 'Invalid image format', status: 400 },
    { id: 2, timestamp: '2023-07-10 12:15:32', endpoint: '/api/v1/text/generate', error: 'Model initialization failed', status: 500 },
    { id: 3, timestamp: '2023-07-09 23:45:12', endpoint: '/api/v1/video/analyze', error: 'Request timeout', status: 408 },
    { id: 4, timestamp: '2023-07-09 18:32:05', endpoint: '/api/v1/audio/transcribe', error: 'Unsupported audio codec', status: 415 },
  ];
  
  // Handle time range change
  const handleTimeRangeChange = (range) => {
    setTimeRange(range);
    // In a real implementation, this would fetch new data for the selected time range
  };
  
  // Handle model selection change
  const handleModelChange = (model) => {
    setSelectedModel(model);
    // In a real implementation, this would filter data for the selected model
  };
  
  return (
    <div className="py-8">
      <div className="samsung-container">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8">
          <div>
            <h1 className="text-3xl font-display font-bold mb-2">Performance Dashboard</h1>
            <p className="text-gray-600">Monitor and analyze your AI platform usage and performance.</p>
          </div>
          
          <div className="flex flex-col sm:flex-row gap-4 mt-4 md:mt-0">
            <div>
              <label htmlFor="timeRange" className="block text-sm font-medium text-gray-700 mb-1">Time Range</label>
              <select
                id="timeRange"
                value={timeRange}
                onChange={(e) => handleTimeRangeChange(e.target.value)}
                className="samsung-input"
              >
                <option value="24h">Last 24 Hours</option>
                <option value="7d">Last 7 Days</option>
                <option value="30d">Last 30 Days</option>
                <option value="90d">Last 90 Days</option>
              </select>
            </div>
            
            <div>
              <label htmlFor="modelSelect" className="block text-sm font-medium text-gray-700 mb-1">Model</label>
              <select
                id="modelSelect"
                value={selectedModel}
                onChange={(e) => handleModelChange(e.target.value)}
                className="samsung-input"
              >
                <option value="all">All Models</option>
                <option value="samsung-text-001">samsung-text-001</option>
                <option value="samsung-text-002">samsung-text-002</option>
                <option value="samsung-vision-001">samsung-vision-001</option>
                <option value="samsung-speech-001">samsung-speech-001</option>
                <option value="samsung-video-001">samsung-video-001</option>
              </select>
            </div>
          </div>
        </div>
        
        {/* System Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4 mb-8">
          <div className="bg-white rounded-samsung shadow-samsung p-4">
            <h3 className="text-sm font-medium text-gray-500">Uptime</h3>
            <p className="text-2xl font-semibold">{systemStats.uptime}</p>
          </div>
          
          <div className="bg-white rounded-samsung shadow-samsung p-4">
            <h3 className="text-sm font-medium text-gray-500">Total Requests</h3>
            <p className="text-2xl font-semibold">{systemStats.totalRequests}</p>
          </div>
          
          <div className="bg-white rounded-samsung shadow-samsung p-4">
            <h3 className="text-sm font-medium text-gray-500">Success Rate</h3>
            <p className="text-2xl font-semibold text-green-600">{systemStats.successRate}</p>
          </div>
          
          <div className="bg-white rounded-samsung shadow-samsung p-4">
            <h3 className="text-sm font-medium text-gray-500">Avg Latency</h3>
            <p className="text-2xl font-semibold">{systemStats.avgLatency}</p>
          </div>
          
          <div className="bg-white rounded-samsung shadow-samsung p-4">
            <h3 className="text-sm font-medium text-gray-500">Active Models</h3>
            <p className="text-2xl font-semibold">{systemStats.activeModels}</p>
          </div>
          
          <div className="bg-white rounded-samsung shadow-samsung p-4">
            <h3 className="text-sm font-medium text-gray-500">Error Rate</h3>
            <p className="text-2xl font-semibold text-red-600">{systemStats.errorRate}</p>
          </div>
        </div>
        
        {/* Charts - First Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <div className="bg-white rounded-samsung shadow-samsung p-6">
            <h2 className="text-lg font-semibold mb-4">API Requests</h2>
            <Line data={requestData} options={lineChartOptions} />
          </div>
          
          <div className="bg-white rounded-samsung shadow-samsung p-6">
            <h2 className="text-lg font-semibold mb-4">Response Latency</h2>
            <Line data={latencyData} options={lineChartOptions} />
          </div>
        </div>
        
        {/* Charts - Second Row */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
          <div className="bg-white rounded-samsung shadow-samsung p-6">
            <h2 className="text-lg font-semibold mb-4">Modality Usage</h2>
            <div className="h-64 flex items-center justify-center">
              <Doughnut data={modalityUsageData} options={doughnutChartOptions} />
            </div>
          </div>
          
          <div className="bg-white rounded-samsung shadow-samsung p-6 lg:col-span-2">
            <h2 className="text-lg font-semibold mb-4">Model Performance</h2>
            <Bar data={modelPerformanceData} options={barChartOptions} />
          </div>
        </div>
        
        {/* Resource Usage Chart */}
        <div className="bg-white rounded-samsung shadow-samsung p-6 mb-8">
          <h2 className="text-lg font-semibold mb-4">Resource Usage</h2>
          <Line data={resourceUsageData} options={resourceChartOptions} />
        </div>
        
        {/* Recent Errors Table */}
        <div className="bg-white rounded-samsung shadow-samsung p-6">
          <h2 className="text-lg font-semibold mb-4">Recent Errors</h2>
          
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead>
                <tr>
                  <th className="px-6 py-3 bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Timestamp</th>
                  <th className="px-6 py-3 bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Endpoint</th>
                  <th className="px-6 py-3 bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Error</th>
                  <th className="px-6 py-3 bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {recentErrors.map((error) => (
                  <tr key={error.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{error.timestamp}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-mono">{error.endpoint}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-red-600">{error.error}</td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-red-100 text-red-800">
                        {error.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          
          {recentErrors.length === 0 && (
            <p className="text-center text-gray-500 py-4">No errors to display</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
