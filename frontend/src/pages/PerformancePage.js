import React, { useState, useEffect } from 'react';
import axios from 'axios';

const PerformancePage = () => {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedTimeframe, setSelectedTimeframe] = useState('day'); // 'hour', 'day', 'week'

  useEffect(() => {
    fetchMetrics();
  }, [selectedTimeframe]);

  const fetchMetrics = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`http://localhost:8000/metrics?timeframe=${selectedTimeframe}`);
      setMetrics(response.data);
      setError('');
    } catch (err) {
      console.error('Error fetching metrics:', err);
      setError('Failed to load performance metrics. Please try again later.');
      // For demo purposes, set mock data when API is not available
      setMetrics(getMockMetrics());
    } finally {
      setLoading(false);
    }
  };

  // Mock data for demonstration purposes
  const getMockMetrics = () => {
    return {
      overall: {
        total_requests: 1287,
        avg_latency_ms: 245.3,
        avg_memory_mb: 512.7,
        throughput_per_second: 8.5
      },
      by_modality: {
        text: {
          requests: 743,
          avg_latency_ms: 120.5,
          avg_memory_mb: 256.3,
          throughput_per_second: 12.8
        },
        image: {
          requests: 312,
          avg_latency_ms: 350.2,
          avg_memory_mb: 768.4,
          throughput_per_second: 6.2
        },
        audio: {
          requests: 156,
          avg_latency_ms: 280.7,
          avg_memory_mb: 512.8,
          throughput_per_second: 7.5
        },
        video: {
          requests: 76,
          avg_latency_ms: 620.3,
          avg_memory_mb: 1024.5,
          throughput_per_second: 3.2
        }
      },
      time_series: {
        timestamps: Array.from({ length: 24 }, (_, i) => {
          const date = new Date();
          date.setHours(date.getHours() - (23 - i));
          return date.toISOString();
        }),
        latency_ms: Array.from({ length: 24 }, () => Math.floor(Math.random() * 300 + 150)),
        memory_mb: Array.from({ length: 24 }, () => Math.floor(Math.random() * 600 + 300)),
        throughput: Array.from({ length: 24 }, () => Math.random() * 10 + 2)
      }
    };
  };

  const renderMetricCard = (title, value, unit, description) => (
    <div className="bg-white rounded-lg shadow p-4">
      <h3 className="text-sm font-medium text-gray-500">{title}</h3>
      <div className="mt-1 flex items-baseline">
        <p className="text-2xl font-semibold text-samsung-blue">{value}</p>
        <p className="ml-1 text-sm font-medium text-gray-500">{unit}</p>
      </div>
      {description && <p className="mt-1 text-xs text-gray-500">{description}</p>}
    </div>
  );

  const renderModalityComparison = () => {
    if (!metrics?.by_modality) return null;
    
    const modalities = Object.keys(metrics.by_modality);
    const maxLatency = Math.max(...modalities.map(m => metrics.by_modality[m].avg_latency_ms));
    const maxMemory = Math.max(...modalities.map(m => metrics.by_modality[m].avg_memory_mb));
    
    return (
      <div className="mt-8">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Performance by Modality</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Latency Comparison */}
          <div className="bg-white rounded-lg shadow p-4">
            <h3 className="text-sm font-medium text-gray-500 mb-4">Average Latency (ms)</h3>
            {modalities.map(modality => (
              <div key={`latency-${modality}`} className="mb-3">
                <div className="flex items-center">
                  <span className="w-16 text-sm text-gray-700 capitalize">{modality}</span>
                  <div className="flex-1 mx-2">
                    <div className="h-4 bg-gray-200 rounded-full">
                      <div 
                        className="h-4 bg-samsung-blue rounded-full" 
                        style={{ width: `${(metrics.by_modality[modality].avg_latency_ms / maxLatency) * 100}%` }}
                      ></div>
                    </div>
                  </div>
                  <span className="w-16 text-sm text-gray-700 text-right">
                    {metrics.by_modality[modality].avg_latency_ms.toFixed(1)}
                  </span>
                </div>
              </div>
            ))}
          </div>
          
          {/* Memory Usage Comparison */}
          <div className="bg-white rounded-lg shadow p-4">
            <h3 className="text-sm font-medium text-gray-500 mb-4">Average Memory Usage (MB)</h3>
            {modalities.map(modality => (
              <div key={`memory-${modality}`} className="mb-3">
                <div className="flex items-center">
                  <span className="w-16 text-sm text-gray-700 capitalize">{modality}</span>
                  <div className="flex-1 mx-2">
                    <div className="h-4 bg-gray-200 rounded-full">
                      <div 
                        className="h-4 bg-samsung-lightblue rounded-full" 
                        style={{ width: `${(metrics.by_modality[modality].avg_memory_mb / maxMemory) * 100}%` }}
                      ></div>
                    </div>
                  </div>
                  <span className="w-16 text-sm text-gray-700 text-right">
                    {metrics.by_modality[modality].avg_memory_mb.toFixed(1)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="max-w-6xl mx-auto">
      <h1 className="text-3xl font-bold text-center mb-8">Performance Metrics</h1>
      
      <div className="mb-6 flex justify-between items-center">
        <h2 className="text-xl font-medium">System Performance</h2>
        <div className="flex space-x-2">
          {['hour', 'day', 'week'].map((timeframe) => (
            <button
              key={timeframe}
              className={`px-3 py-1 text-sm rounded-md ${selectedTimeframe === timeframe ? 'bg-samsung-blue text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}`}
              onClick={() => setSelectedTimeframe(timeframe)}
            >
              {timeframe.charAt(0).toUpperCase() + timeframe.slice(1)}
            </button>
          ))}
        </div>
      </div>
      
      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-samsung-blue"></div>
        </div>
      ) : error ? (
        <div className="bg-red-50 p-4 rounded-md text-red-700">{error}</div>
      ) : metrics ? (
        <div>
          {/* Overall Metrics */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {renderMetricCard('Total Requests', metrics.overall.total_requests, '', 'Total number of API requests processed')}
            {renderMetricCard('Avg. Latency', metrics.overall.avg_latency_ms.toFixed(1), 'ms', 'Average response time')}
            {renderMetricCard('Avg. Memory', metrics.overall.avg_memory_mb.toFixed(1), 'MB', 'Average memory consumption')}
            {renderMetricCard('Throughput', metrics.overall.throughput_per_second.toFixed(1), '/sec', 'Requests processed per second')}
          </div>
          
          {/* Modality Comparison */}
          {renderModalityComparison()}
          
          {/* Request Distribution */}
          <div className="mt-8">
            <h2 className="text-lg font-medium text-gray-900 mb-4">Request Distribution</h2>
            <div className="bg-white rounded-lg shadow p-4">
              <div className="flex justify-center">
                <div className="w-64 h-64">
                  {/* This would be a pie chart in a real implementation */}
                  <div className="relative w-full h-full rounded-full overflow-hidden">
                    {Object.entries(metrics.by_modality).map(([modality, data], index, arr) => {
                      const total = Object.values(metrics.by_modality).reduce((sum, m) => sum + m.requests, 0);
                      const percentage = (data.requests / total) * 100;
                      let rotation = 0;
                      for (let i = 0; i < index; i++) {
                        const prevModality = Object.keys(metrics.by_modality)[i];
                        const prevPercentage = (metrics.by_modality[prevModality].requests / total) * 100;
                        rotation += prevPercentage * 3.6; // 3.6 degrees per percentage point (360 / 100)
                      }
                      
                      const colors = {
                        text: 'bg-samsung-blue',
                        image: 'bg-samsung-lightblue',
                        audio: 'bg-samsung-green',
                        video: 'bg-samsung-purple'
                      };
                      
                      return (
                        <div 
                          key={modality}
                          className={`absolute inset-0 ${colors[modality] || 'bg-gray-300'}`}
                          style={{
                            clipPath: `conic-gradient(from ${rotation}deg, transparent 0%, transparent 0%, currentColor ${percentage}%, transparent ${percentage}%)`,
                            color: 'white'
                          }}
                        ></div>
                      );
                    })}
                    <div className="absolute inset-4 bg-white rounded-full flex items-center justify-center">
                      <span className="text-lg font-medium text-gray-700">{metrics.overall.total_requests}</span>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-2">
                {Object.entries(metrics.by_modality).map(([modality, data]) => {
                  const total = Object.values(metrics.by_modality).reduce((sum, m) => sum + m.requests, 0);
                  const percentage = ((data.requests / total) * 100).toFixed(1);
                  
                  const colors = {
                    text: 'bg-samsung-blue',
                    image: 'bg-samsung-lightblue',
                    audio: 'bg-samsung-green',
                    video: 'bg-samsung-purple'
                  };
                  
                  return (
                    <div key={modality} className="flex items-center">
                      <div className={`w-3 h-3 rounded-full ${colors[modality] || 'bg-gray-300'} mr-2`}></div>
                      <div>
                        <p className="text-xs font-medium text-gray-700 capitalize">{modality}</p>
                        <p className="text-xs text-gray-500">{data.requests} ({percentage}%)</p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};

export default PerformancePage;
