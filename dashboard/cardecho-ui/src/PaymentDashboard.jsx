import React, { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, LineChart, Line } from 'recharts';
import { TrendingDown, AlertCircle, HelpCircle, FileText, Lightbulb, ExternalLink, X } from 'lucide-react';

const PaymentDashboard = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [showFAQGuide, setShowFAQGuide] = useState(false);
  const [showSolutions, setShowSolutions] = useState(false);
  const [selectedPlatform, setSelectedPlatform] = useState('');
  const [overviewChartType, setOverviewChartType] = useState('posts'); // 'posts' or 'sentiment'
  const [platformChartType, setPlatformChartType] = useState('sentiment'); // 'posts' or 'sentiment'
  const [selectedCategory, setSelectedCategory] = useState(null);
  const timeframe = '16 Sep 2025 - 16 Mar 2026';

  // Mock data
  const overviewMetrics = {
    paypal: { sentiment: -0.68, posts: 2847, color: '#0070BA' },
    cashapp: { sentiment: -0.72, posts: 3124, color: '#00D632' },
    venmo: { sentiment: -0.58, posts: 1956, color: '#F59E0B' }
  };

  const monthlyData = [
    { month: 'Jan', paypal: 542, cashapp: 598, venmo: 387, paypalSent: -0.62, cashappSent: -0.68, venmoSent: -0.55 },
    { month: 'Feb', paypal: 589, cashapp: 634, venmo: 401, paypalSent: -0.65, cashappSent: -0.70, venmoSent: -0.57 },
    { month: 'Mar', paypal: 612, cashapp: 671, venmo: 423, paypalSent: -0.69, cashappSent: -0.73, venmoSent: -0.59 },
    { month: 'Apr', paypal: 558, cashapp: 623, venmo: 389, paypalSent: -0.68, cashappSent: -0.72, venmoSent: -0.58 },
    { month: 'May', paypal: 546, cashapp: 598, venmo: 356, paypalSent: -0.71, cashappSent: -0.75, venmoSent: -0.60 }
  ];

  const questionIntensity = [
    { category: 'Account Access', PayPal: 75, CashApp: 82, Venmo: 68 },
    { category: 'Transfer Times', PayPal: 58, CashApp: 62, Venmo: 55 },
    { category: 'Fees & Charges', PayPal: 52, CashApp: 45, Venmo: 38 },
    { category: 'Verification', PayPal: 70, CashApp: 65, Venmo: 72 },
    { category: 'Customer Support', PayPal: 68, CashApp: 88, Venmo: 64 },
    { category: 'Transaction Issues', PayPal: 62, CashApp: 71, Venmo: 58 }
  ];

  const complaintIntensity = [
    { category: 'Account Issues', PayPal: 85, CashApp: 72, Venmo: 68 },
    { category: 'Transaction Problems', PayPal: 65, CashApp: 78, Venmo: 62 },
    { category: 'Customer Service', PayPal: 78, CashApp: 92, Venmo: 75 },
    { category: 'Security/Fraud', PayPal: 58, CashApp: 88, Venmo: 70 },
    { category: 'Fees', PayPal: 52, CashApp: 45, Venmo: 38 },
    { category: 'Money Holds', PayPal: 82, CashApp: 56, Venmo: 61 }
  ];

  const platformData = {
    paypal: {
      totalQuestions: 2543,
      totalComplaints: 3891,
      questions: [
        { rank: 1, question: 'Why is my account limited?', count: 487, category: 'Account Access' },
        { rank: 2, question: 'How long does money hold last?', count: 412, category: 'Money Holds' },
        { rank: 3, question: 'How do I contact PayPal support?', count: 389, category: 'Customer Support' },
        { rank: 4, question: 'Why was my payment held?', count: 356, category: 'Money Holds' },
        { rank: 5, question: 'How to verify my account?', count: 298, category: 'Verification' }
      ],
      complaints: [
        { rank: 1, complaint: 'Account frozen without warning', count: 456, severity: 'Critical', category: 'Account Issues' },
        { rank: 2, complaint: 'Money held for 21+ days', count: 389, severity: 'High', category: 'Money Holds' },
        { rank: 3, complaint: 'Account limited after receiving payment', count: 401, severity: 'Critical', category: 'Account Issues' },
        { rank: 4, complaint: 'Cannot reach customer service', count: 334, severity: 'High', category: 'Customer Service' },
        { rank: 5, complaint: 'Funds withdrawn without authorization', count: 289, severity: 'Critical', category: 'Security/Fraud' }
      ],
      trend: [
        { month: 'Jan', sentiment: -0.62, posts: 542 },
        { month: 'Feb', sentiment: -0.65, posts: 589 },
        { month: 'Mar', sentiment: -0.69, posts: 612 },
        { month: 'Apr', sentiment: -0.68, posts: 558 },
        { month: 'May', sentiment: -0.71, posts: 546 }
      ],
      samplePosts: {
        'Account Access': [
          { title: 'Account permanently limited - no explanation given', url: 'https://reddit.com/r/paypal/example1', sentiment: -0.92 },
          { title: 'Been waiting 3 weeks for account review', url: 'https://reddit.com/r/paypal/example2', sentiment: -0.78 },
          { title: 'How long does account limitation usually last?', url: 'https://reddit.com/r/paypal/example3', sentiment: -0.45 }
        ],
        'Money Holds': [
          { title: '21 day hold on friends and family payment???', url: 'https://reddit.com/r/paypal/example4', sentiment: -0.88 },
          { title: 'PayPal holding $5000 for no reason', url: 'https://reddit.com/r/paypal/example5', sentiment: -0.95 },
          { title: 'Is there a way to release hold faster?', url: 'https://reddit.com/r/paypal/example6', sentiment: -0.52 }
        ],
        'Customer Support': [
          { title: 'Impossible to reach a real human at PayPal', url: 'https://reddit.com/r/paypal/example7', sentiment: -0.86 },
          { title: 'Support keeps giving automated responses', url: 'https://reddit.com/r/paypal/example8', sentiment: -0.79 }
        ]
      }
    },
    cashapp: {
      totalQuestions: 2987,
      totalComplaints: 4234,
      questions: [
        { rank: 1, question: 'How do I contact Cash App support?', count: 623, category: 'Customer Support' },
        { rank: 2, question: 'Why was my account closed?', count: 498, category: 'Account Access' },
        { rank: 3, question: 'How to get refund for scam?', count: 445, category: 'Security/Fraud' },
        { rank: 4, question: 'Why is my card declining?', count: 389, category: 'Transaction Issues' },
        { rank: 5, question: 'How long for direct deposit?', count: 356, category: 'Transfer Times' }
      ],
      complaints: [
        { rank: 1, complaint: 'No phone support available', count: 567, severity: 'Critical', category: 'Customer Service' },
        { rank: 2, complaint: 'Account closed with money inside', count: 489, severity: 'Critical', category: 'Account Issues' },
        { rank: 3, complaint: 'Scammed with no recourse', count: 456, severity: 'Critical', category: 'Security/Fraud' },
        { rank: 4, complaint: 'Unauthorized transactions not refunded', count: 412, severity: 'Critical', category: 'Security/Fraud' },
        { rank: 5, complaint: 'Account locked during verification', count: 378, severity: 'High', category: 'Verification' }
      ],
      trend: [
        { month: 'Jan', sentiment: -0.68, posts: 598 },
        { month: 'Feb', sentiment: -0.70, posts: 634 },
        { month: 'Mar', sentiment: -0.73, posts: 671 },
        { month: 'Apr', sentiment: -0.72, posts: 623 },
        { month: 'May', sentiment: -0.75, posts: 598 }
      ],
      samplePosts: {
        'Customer Support': [
          { title: 'Cash App has literally ZERO customer service', url: 'https://reddit.com/r/cashapp/example1', sentiment: -0.94 },
          { title: 'Been trying to reach support for 2 weeks', url: 'https://reddit.com/r/cashapp/example2', sentiment: -0.87 },
          { title: 'Does Cash App even have phone support?', url: 'https://reddit.com/r/cashapp/example3', sentiment: -0.62 }
        ],
        'Account Issues': [
          { title: 'Account closed and they kept my $2000', url: 'https://reddit.com/r/cashapp/example4', sentiment: -0.98 },
          { title: 'Closed account without explanation', url: 'https://reddit.com/r/cashapp/example5', sentiment: -0.91 }
        ]
      }
    },
    venmo: {
      totalQuestions: 1876,
      totalComplaints: 2654,
      questions: [
        { rank: 1, question: 'Why was my payment declined?', count: 378, category: 'Transaction Issues' },
        { rank: 2, question: 'How to verify identity?', count: 345, category: 'Verification' },
        { rank: 3, question: 'How long to transfer to bank?', count: 312, category: 'Transfer Times' },
        { rank: 4, question: 'Why is my account frozen?', count: 289, category: 'Account Access' },
        { rank: 5, question: 'How to contact Venmo support?', count: 267, category: 'Customer Support' }
      ],
      complaints: [
        { rank: 1, complaint: 'Account frozen after adding funds', count: 312, severity: 'Critical', category: 'Account Issues' },
        { rank: 2, complaint: 'Identity verification fails repeatedly', count: 289, severity: 'High', category: 'Verification' },
        { rank: 3, complaint: 'Payments reversed without notice', count: 267, severity: 'Critical', category: 'Transaction Problems' },
        { rank: 4, complaint: 'Scammed on purchase protection', count: 245, severity: 'High', category: 'Security/Fraud' },
        { rank: 5, complaint: 'Money stuck in pending', count: 223, severity: 'Medium', category: 'Transaction Problems' }
      ],
      trend: [
        { month: 'Jan', sentiment: -0.55, posts: 387 },
        { month: 'Feb', sentiment: -0.57, posts: 401 },
        { month: 'Mar', sentiment: -0.59, posts: 423 },
        { month: 'Apr', sentiment: -0.58, posts: 389 },
        { month: 'May', sentiment: -0.60, posts: 356 }
      ],
      samplePosts: {
        'Account Issues': [
          { title: 'Venmo froze my account right after I added money', url: 'https://reddit.com/r/venmo/example1', sentiment: -0.89 },
          { title: 'Account restricted for no reason', url: 'https://reddit.com/r/venmo/example2', sentiment: -0.82 }
        ],
        'Verification': [
          { title: 'Identity verification keeps failing', url: 'https://reddit.com/r/venmo/example3', sentiment: -0.76 },
          { title: 'Uploaded ID 5 times still not verified', url: 'https://reddit.com/r/venmo/example4', sentiment: -0.84 }
        ]
      }
    }
  };

  const COLORS = ['#0070BA', '#00D632', '#F59E0B'];

  const Toggle = ({ checked, onChange, leftLabel = 'Post Volume', rightLabel = 'Sentiment' }) => (
    <div className="flex items-center gap-3">
      <span className={`text-sm ${!checked ? 'font-semibold text-gray-900' : 'text-gray-500'}`}>{leftLabel}</span>
      <button
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${checked ? 'bg-blue-600' : 'bg-gray-300'}`}
      >
        <span
          className={`inline-block h-5 w-5 transform rounded-full bg-white transition-transform ${checked ? 'translate-x-5' : 'translate-x-1'}`}
        />
      </button>
      <span className={`text-sm ${checked ? 'font-semibold text-gray-900' : 'text-gray-500'}`}>{rightLabel}</span>
    </div>
  );

  const CategoryModal = ({ category, platform, type, onClose }) => {
    const posts = platformData[platform].samplePosts[category] || [];
    const categoryType = type === 'question' ? 'Questions' : 'Complaints';
    
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
        <div className="bg-white rounded-lg shadow-xl max-w-3xl w-full max-h-[80vh] overflow-hidden">
          <div className="p-6 border-b flex items-center justify-between">
            <h3 className="text-xl font-bold">
              {category} - {categoryType}
            </h3>
            <button onClick={onClose} className="text-gray-500 hover:text-gray-700">
              <X className="w-6 h-6" />
            </button>
          </div>
          <div className="p-6 overflow-y-auto max-h-[60vh]">
            <div className="space-y-3">
              {posts.length > 0 ? posts.map((post, idx) => (
                <div key={idx} className="p-4 bg-gray-50 rounded border-l-4 border-blue-500 hover:bg-gray-100 transition-colors">
                  <a href={post.url} target="_blank" rel="noopener noreferrer" className="flex items-start justify-between gap-3">
                    <div className="flex-1">
                      <h4 className="font-medium text-gray-900 mb-2 hover:text-blue-600">{post.title}</h4>
                      <div className="flex items-center gap-3 text-sm">
                        <span className={`px-2 py-1 rounded ${
                          post.sentiment < -0.7 ? 'bg-red-100 text-red-700' :
                          post.sentiment < -0.4 ? 'bg-orange-100 text-orange-700' :
                          'bg-yellow-100 text-yellow-700'
                        }`}>
                          Sentiment: {post.sentiment}
                        </span>
                      </div>
                    </div>
                    <ExternalLink className="w-5 h-5 text-gray-400 flex-shrink-0" />
                  </a>
                </div>
              )) : (
                <p className="text-gray-500 text-center py-8">No sample posts available for this category</p>
              )}
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderOverview = () => (
    <div className="space-y-3">
      {/* Hero Metrics */}
      <div className="grid grid-cols-3 gap-3">
        {Object.entries(overviewMetrics).map(([platform, data]) => (
          <div key={platform} className="bg-white p-4 rounded-lg shadow-md border-l-4" style={{ borderLeftColor: data.color }}>
            <h3 className="text-base font-semibold capitalize mb-1">{platform}</h3>
            <div className="space-y-2">
              <div>
                <p className="text-xs text-gray-600">Avg Sentiment Score</p>
                <p className="text-2xl font-bold text-red-600">{data.sentiment}</p>
              </div>
              <div>
                <p className="text-xs text-gray-600">Total Posts</p>
                <p className="text-lg font-semibold">{data.posts.toLocaleString()}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Monthly Trends (on top) */}
      <div className="bg-white p-4 rounded-lg shadow-md">
          <div className="flex items-center justify-between mb-1">
            <h3 className="text-lg font-semibold">Monthly Trends</h3>
            <Toggle
              checked={overviewChartType === 'sentiment'}
              onChange={(val) => setOverviewChartType(val ? 'sentiment' : 'posts')}
            />
          </div>
          <ResponsiveContainer width="100%" height={220}>
            {overviewChartType === 'posts' ? (
              <LineChart data={monthlyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis label={{ value: 'Number of Posts', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Line type="monotone" dataKey="paypal" stroke="#0070BA" strokeWidth={2} name="PayPal" />
                <Line type="monotone" dataKey="cashapp" stroke="#00D632" strokeWidth={2} name="CashApp" />
                <Line type="monotone" dataKey="venmo" stroke="#F59E0B" strokeWidth={2} name="Venmo" />
              </LineChart>
            ) : (
              <LineChart data={monthlyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis domain={[-1, 0]} label={{ value: 'Sentiment Score', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Line type="monotone" dataKey="paypalSent" stroke="#0070BA" strokeWidth={2} name="PayPal" />
                <Line type="monotone" dataKey="cashappSent" stroke="#00D632" strokeWidth={2} name="CashApp" />
                <Line type="monotone" dataKey="venmoSent" stroke="#F59E0B" strokeWidth={2} name="Venmo" />
              </LineChart>
            )}
          </ResponsiveContainer>
        </div>

      {/* Radars side-by-side */}
      <div className="grid grid-cols-2 gap-3">
        <div className="bg-white p-4 rounded-lg shadow-md">
          <h3 className="text-base font-semibold mb-2">Question Intensity by Category</h3>
          <ResponsiveContainer width="100%" height={200}>
            <RadarChart data={questionIntensity}>
              <PolarGrid />
              <PolarAngleAxis dataKey="category" />
              <PolarRadiusAxis angle={90} domain={[0, 100]} />
              <Tooltip />
              <Radar name="PayPal" dataKey="PayPal" stroke="#0070BA" fill="#0070BA" fillOpacity={0.3} />
              <Radar name="CashApp" dataKey="CashApp" stroke="#00D632" fill="#00D632" fillOpacity={0.3} />
              <Radar name="Venmo" dataKey="Venmo" stroke="#F59E0B" fill="#F59E0B" fillOpacity={0.3} />
            </RadarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-4 rounded-lg shadow-md">
          <h3 className="text-base font-semibold mb-2">Complaint Intensity by Category</h3>
          <ResponsiveContainer width="100%" height={200}>
            <RadarChart data={complaintIntensity}>
              <PolarGrid />
              <PolarAngleAxis dataKey="category" />
              <PolarRadiusAxis angle={90} domain={[0, 100]} />
              <Tooltip />
              <Radar name="PayPal" dataKey="PayPal" stroke="#0070BA" fill="#0070BA" fillOpacity={0.3} />
              <Radar name="CashApp" dataKey="CashApp" stroke="#00D632" fill="#00D632" fillOpacity={0.3} />
              <Radar name="Venmo" dataKey="Venmo" stroke="#F59E0B" fill="#F59E0B" fillOpacity={0.3} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );

  const renderPlatformTab = (platform) => {
    const data = platformData[platform];
    const platformName = platform.charAt(0).toUpperCase() + platform.slice(1);
    const platformColor = overviewMetrics[platform].color;

    if (showFAQGuide) {
      return (
        <div className="bg-white p-8 rounded-lg shadow-md">
          <button 
            onClick={() => setShowFAQGuide(false)}
            className="mb-4 text-blue-600 hover:text-blue-800 flex items-center gap-2"
          >
            ← Back to Dashboard
          </button>
          <h2 className="text-2xl font-bold mb-6" style={{ color: platformColor }}>
            {platformName} User Guide - Frequently Asked Questions
          </h2>
          <div className="prose max-w-none space-y-6">
            {data.questions.slice(0, 5).map((q, idx) => (
              <div key={idx} className="border-l-4 pl-4 py-2" style={{ borderLeftColor: platformColor }}>
                <h3 className="font-semibold text-lg mb-2">Q: {q.question}</h3>
                <p className="text-gray-700">
                  <strong>A:</strong> [AI-Generated answer would appear here based on analyzing the actual post content 
                  and common responses from the community. This would provide clear, step-by-step guidance 
                  addressing this frequently asked question.]
                </p>
                <p className="text-sm text-gray-500 mt-2">Asked {q.count} times across analyzed posts</p>
              </div>
            ))}
          </div>
          <div className="mt-8 p-4 bg-gray-50 rounded">
            <p className="text-sm text-gray-600">
              <strong>Note:</strong> This FAQ guide is generated from {data.totalQuestions.toLocaleString()} 
              user questions. Answers are synthesized from community discussions and should be verified with official documentation.
            </p>
          </div>
        </div>
      );
    }

    if (showSolutions) {
      return (
        <div className="bg-white p-8 rounded-lg shadow-md">
          <button 
            onClick={() => setShowSolutions(false)}
            className="mb-4 text-blue-600 hover:text-blue-800 flex items-center gap-2"
          >
            ← Back to Dashboard
          </button>
          <h2 className="text-2xl font-bold mb-6" style={{ color: platformColor }}>
            {platformName} - AI Solution Recommendations
          </h2>
          <div className="space-y-6">
            {data.complaints.slice(0, 4).map((c, idx) => (
              <div key={idx} className="border rounded-lg p-6 bg-gray-50">
                <div className="flex items-start justify-between mb-3">
                  <h3 className="font-semibold text-lg">{c.complaint}</h3>
                  <span className={`px-3 py-1 rounded text-sm font-medium ${
                    c.severity === 'Critical' ? 'bg-red-100 text-red-700' :
                    c.severity === 'High' ? 'bg-orange-100 text-orange-700' :
                    'bg-yellow-100 text-yellow-700'
                  }`}>
                    {c.severity}
                  </span>
                </div>
                <p className="text-sm text-gray-600 mb-4">Frequency: {c.count} mentions</p>
                
                <div className="space-y-3 text-sm">
                  <div>
                    <h4 className="font-semibold text-gray-700 mb-1">Root Cause Analysis:</h4>
                    <p className="text-gray-600">[AI analysis of why this issue occurs based on user posts - e.g., automated fraud detection systems, lack of appeal process, unclear communication]</p>
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-700 mb-1">Recommended Solutions:</h4>
                    <ul className="text-gray-600 list-disc list-inside space-y-1">
                      <li>Improve communication and transparency around account actions</li>
                      <li>Implement clearer appeal process with human review</li>
                      <li>Provide real-time notifications before restrictions</li>
                    </ul>
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-700 mb-1">User Workarounds (from posts):</h4>
                    <p className="text-gray-600">[Common solutions users have found - e.g., contacting BBB, filing CFPB complaints, using alternative platforms]</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
          <div className="mt-8 bg-blue-50 p-6 rounded-lg border border-blue-200">
            <h3 className="font-semibold mb-3">Priority Recommendation</h3>
            <p className="text-sm">
              Based on frequency and severity analysis, <strong>{platformName}</strong> should prioritize addressing 
              "{data.complaints[0].complaint}" ({data.complaints[0].count} mentions, {data.complaints[0].severity} severity) 
              as this has the highest impact on user sentiment.
            </p>
          </div>
        </div>
      );
    }

    const totalPosts = data.totalQuestions + data.totalComplaints;
    return (
      <div className="space-y-6">
        {/* Platform Overview - 4 Cards */}
        <div className="grid grid-cols-4 gap-4">
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-sm text-gray-600 mb-1">Sentiment Score</h3>
            <p className="text-3xl font-bold text-red-600">{overviewMetrics[platform].sentiment}</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-sm text-gray-600 mb-1">Total Posts</h3>
            <p className="text-3xl font-bold">{totalPosts.toLocaleString()}</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-sm text-gray-600 mb-1">Questions</h3>
            <p className="text-3xl font-bold text-blue-600">{data.totalQuestions.toLocaleString()}</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-sm text-gray-600 mb-1">Complaints</h3>
            <p className="text-3xl font-bold text-red-600">{data.totalComplaints.toLocaleString()}</p>
          </div>
        </div>

        {/* Sentiment/Posts Trend with Toggle */}
        <div className="bg-white p-6 rounded-lg shadow-md">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-lg font-semibold">Trend Over Time</h3>
            <Toggle
              checked={platformChartType === 'posts'}
              onChange={(val) => setPlatformChartType(val ? 'posts' : 'sentiment')}
              leftLabel="Sentiment"
              rightLabel="Post Volume"
            />
          </div>
          <ResponsiveContainer width="100%" height={220}>
            {platformChartType === 'sentiment' ? (
              <LineChart data={data.trend}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis domain={[-1, 0]} label={{ value: 'Sentiment', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Line type="monotone" dataKey="sentiment" stroke={platformColor} strokeWidth={2} />
              </LineChart>
            ) : (
              <LineChart data={data.trend}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis label={{ value: 'Posts', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Line type="monotone" dataKey="posts" stroke={platformColor} strokeWidth={2} />
              </LineChart>
            )}
          </ResponsiveContainer>
        </div>

        {/* Questions and Complaints Side by Side */}
        <div className="grid grid-cols-2 gap-6">
          {/* Most Common Questions */}
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold flex items-center gap-2">
                <HelpCircle className="w-5 h-5" style={{ color: platformColor }} />
                Top 5 Questions
              </h3>
              <button 
                onClick={() => {
                  setShowFAQGuide(true);
                  setSelectedPlatform(platform);
                }}
                className="px-3 py-1 rounded text-white text-sm font-medium hover:opacity-90 transition-opacity flex items-center gap-1"
                style={{ backgroundColor: platformColor }}
              >
                <FileText className="w-4 h-4" />
                FAQ Guide
              </button>
            </div>
            <div className="space-y-2">
              {data.questions.map((q) => (
                <div 
                  key={q.rank} 
                  className="p-3 bg-gray-50 rounded hover:bg-blue-50 cursor-pointer transition-colors"
                  onClick={() => setSelectedCategory({ category: q.category, platform, type: 'question' })}
                >
                  <div className="flex items-start gap-3">
                    <span className="text-lg font-bold text-gray-400">#{q.rank}</span>
                    <div className="flex-1">
                      <p className="text-sm mb-1">{q.question}</p>
                      <div className="flex items-center justify-between">
                        <span className="text-xs text-gray-500">{q.category}</span>
                        <span className="text-xs font-semibold text-blue-600">{q.count} asks</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Most Common Complaints */}
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold flex items-center gap-2">
                <AlertCircle className="w-5 h-5 text-red-600" />
                Top 5 Complaints
              </h3>
              <button 
                onClick={() => {
                  setShowSolutions(true);
                  setSelectedPlatform(platform);
                }}
                className="px-3 py-1 bg-red-600 text-white rounded text-sm font-medium hover:bg-red-700 transition-colors flex items-center gap-1"
              >
                <Lightbulb className="w-4 h-4" />
                Solutions
              </button>
            </div>
            <div className="space-y-2">
              {data.complaints.map((c) => (
                <div 
                  key={c.rank} 
                  className="p-3 bg-red-50 rounded hover:bg-red-100 cursor-pointer transition-colors border-l-4 border-red-400"
                  onClick={() => setSelectedCategory({ category: c.category, platform, type: 'complaint' })}
                >
                  <div className="flex items-start gap-3">
                    <span className="text-lg font-bold text-gray-400">#{c.rank}</span>
                    <div className="flex-1">
                      <p className="text-sm mb-1">{c.complaint}</p>
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <span className="text-xs text-gray-500">{c.category}</span>
                          <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                            c.severity === 'Critical' ? 'bg-red-200 text-red-800' :
                            c.severity === 'High' ? 'bg-orange-200 text-orange-800' :
                            'bg-yellow-200 text-yellow-800'
                          }`}>
                            {c.severity}
                          </span>
                        </div>
                        <span className="text-xs font-semibold text-red-700">{c.count}</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gray-100 overflow-hidden">
      {/* Header */}
      <div className="bg-white shadow-md">
        <div className="w-full px-4 py-3 flex items-start justify-between">
          <div>
            <h1 className="text-xl font-bold text-gray-800">Payment Platform Analysis Dashboard</h1>
            <p className="text-xs text-gray-600 mt-1">Reddit Sentiment & Competitor Analysis</p>
          </div>
          <div className="text-right">
            <p className="text-[11px] text-gray-500">Timeframe</p>
            <p className="text-xs font-medium text-gray-700">{timeframe}</p>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white border-b">
        <div className="w-full px-4">
          <div className="flex gap-1">
            <button
              onClick={() => {
                setActiveTab('overview');
                setShowFAQGuide(false);
                setShowSolutions(false);
              }}
              className={`px-4 py-2 font-medium transition-colors ${
                activeTab === 'overview'
                  ? 'border-b-2 border-blue-600 text-blue-600'
                  : 'text-gray-600 hover:text-gray-800'
              }`}
            >
              Competitor Analysis
            </button>
            <button
              onClick={() => {
                setActiveTab('paypal');
                setShowFAQGuide(false);
                setShowSolutions(false);
              }}
              className={`px-4 py-2 font-medium transition-colors ${
                activeTab === 'paypal'
                  ? 'border-b-2 border-blue-600 text-blue-600'
                  : 'text-gray-600 hover:text-gray-800'
              }`}
            >
              PayPal
            </button>
            <button
              onClick={() => {
                setActiveTab('cashapp');
                setShowFAQGuide(false);
                setShowSolutions(false);
              }}
              className={`px-4 py-2 font-medium transition-colors ${
                activeTab === 'cashapp'
                  ? 'border-b-2 border-blue-600 text-blue-600'
                  : 'text-gray-600 hover:text-gray-800'
              }`}
            >
              CashApp
            </button>
            <button
              onClick={() => {
                setActiveTab('venmo');
                setShowFAQGuide(false);
                setShowSolutions(false);
              }}
              className={`px-4 py-2 font-medium transition-colors ${
                activeTab === 'venmo'
                  ? 'border-b-2 border-blue-600 text-blue-600'
                  : 'text-gray-600 hover:text-gray-800'
              }`}
            >
              Venmo
            </button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="w-full px-4 py-4">
        {activeTab === 'overview' && renderOverview()}
        {activeTab === 'paypal' && renderPlatformTab('paypal')}
        {activeTab === 'cashapp' && renderPlatformTab('cashapp')}
        {activeTab === 'venmo' && renderPlatformTab('venmo')}
      </div>

      {/* Category Modal */}
      {selectedCategory && (
        <CategoryModal
          category={selectedCategory.category}
          platform={selectedCategory.platform}
          type={selectedCategory.type}
          onClose={() => setSelectedCategory(null)}
        />
      )}
    </div>
  );
};

export default PaymentDashboard;


