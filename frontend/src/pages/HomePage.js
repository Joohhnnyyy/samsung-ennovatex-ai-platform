import React from 'react';
import { Link } from 'react-router-dom';

const HomePage = () => {
  const features = [
    {
      title: 'Multimodal AI',
      description: 'Seamlessly integrate text, image, audio, and video processing in a unified platform.',
      icon: (
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6">
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 17.25v1.007a3 3 0 01-.879 2.122L7.5 21h9l-.621-.621A3 3 0 0115 18.257V17.25m6-12V15a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 15V5.25m18 0A2.25 2.25 0 0018.75 3H5.25A2.25 2.25 0 003 5.25m18 0V12a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 12V5.25" />
        </svg>
      ),
    },
    {
      title: 'Adaptive Architecture',
      description: 'Flexible adapter system that easily integrates with new foundation models and modalities.',
      icon: (
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6">
          <path strokeLinecap="round" strokeLinejoin="round" d="M14.25 9.75L16.5 12l-2.25 2.25m-4.5 0L7.5 12l2.25-2.25M6 20.25h12A2.25 2.25 0 0020.25 18V6A2.25 2.25 0 0018 3.75H6A2.25 2.25 0 003.75 6v12A2.25 2.25 0 006 20.25z" />
        </svg>
      ),
    },
    {
      title: 'Performance Metrics',
      description: 'Comprehensive tracking of latency, throughput, and resource utilization across all models.',
      icon: (
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6">
          <path strokeLinecap="round" strokeLinejoin="round" d="M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 013 19.875v-6.75zM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 01-1.125-1.125V8.625zM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 01-1.125-1.125V4.125z" />
        </svg>
      ),
    },
  ];

  return (
    <div>
      {/* Hero Section */}
      <div className="samsung-gradient-bg text-white py-20">
        <div className="samsung-container">
          <div className="max-w-3xl">
            <h1 className="text-4xl md:text-5xl font-display font-bold mb-6">
              Samsung EnnovateX AI Platform
            </h1>
            <p className="text-xl mb-8">
              Unifying multimodal AI capabilities for next-generation Samsung products and services.
            </p>
            <div className="flex flex-wrap gap-4">
              <Link to="/demo" className="samsung-button bg-white text-samsung-blue hover:bg-gray-100">
                Try Demo
              </Link>
              <Link to="/docs" className="samsung-button-secondary bg-transparent text-white border-white hover:bg-samsung-darkBlue hover:bg-opacity-20">
                View Documentation
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="py-16 bg-white">
        <div className="samsung-container">
          <h2 className="text-3xl font-display font-bold text-center mb-12">Key Features</h2>
          <div className="grid md:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <div key={index} className="samsung-card flex flex-col items-center text-center">
                <div className="rounded-full bg-samsung-blue bg-opacity-10 p-4 text-samsung-blue mb-4">
                  {feature.icon}
                </div>
                <h3 className="text-xl font-bold mb-2">{feature.title}</h3>
                <p className="text-gray-600">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Use Cases Section */}
      <div className="py-16 bg-samsung-gray">
        <div className="samsung-container">
          <h2 className="text-3xl font-display font-bold text-center mb-12">Use Cases</h2>
          <div className="grid md:grid-cols-2 gap-8">
            <div className="samsung-card">
              <h3 className="text-xl font-bold mb-4">Smart Home Integration</h3>
              <p className="text-gray-600 mb-4">
                Enhance Samsung smart home devices with multimodal AI capabilities for voice, vision, and contextual understanding.
              </p>
              <ul className="list-disc list-inside text-gray-600 space-y-2">
                <li>Voice-controlled appliance management</li>
                <li>Visual object recognition for smart refrigerators</li>
                <li>Contextual scene understanding for security systems</li>
              </ul>
            </div>
            <div className="samsung-card">
              <h3 className="text-xl font-bold mb-4">Mobile Experience</h3>
              <p className="text-gray-600 mb-4">
                Transform mobile interactions with advanced AI features that combine multiple input modalities.
              </p>
              <ul className="list-disc list-inside text-gray-600 space-y-2">
                <li>Enhanced photo editing with text prompts</li>
                <li>Real-time translation of speech and text</li>
                <li>Multimodal search across device content</li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* CTA Section */}
      <div className="py-16 bg-samsung-blue text-white">
        <div className="samsung-container text-center">
          <h2 className="text-3xl font-display font-bold mb-6">Ready to Transform Your AI Capabilities?</h2>
          <p className="text-xl mb-8 max-w-2xl mx-auto">
            Start building with Samsung EnnovateX AI Platform today and unlock the power of multimodal AI.
          </p>
          <Link to="/demo" className="samsung-button bg-white text-samsung-blue hover:bg-gray-100 inline-block">
            Get Started
          </Link>
        </div>
      </div>
    </div>
  );
};

export default HomePage;
