import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { apiFetch } from '../../services/api';
import { Clock } from 'lucide-react';


export const BankAnalytics: React.FC = () => {
  const [analytics, setAnalytics] = useState<any>(null);
  const [selectedMonth, setSelectedMonth] = useState<string | null>(null);


  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    try {
      const data = await apiFetch('/appointment/bank-analytics/');
      setAnalytics(data);
    } catch (error) {
      console.error('Failed to load bank analytics', error);
    }
  };


  if (!analytics) return <div>Loading...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold text-gray-900">Bank Analytics</h1>
        <p className="text-gray-600 mt-1">Performance metrics for your blood bank</p>
      </div>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Average Response Time</CardTitle>
          <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
            <Clock className="w-6 h-6 text-blue-600" />
          </div>
        </CardHeader>
        <CardContent>
          <div className="text-4xl font-semibold text-blue-600">{analytics.avgResponseTime}</div>
          <p className="text-sm text-gray-600 mt-1">For emergency requests</p>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Donations Per Month</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>

              <BarChart data={analytics.donationsPerMonth}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="month" stroke="#666" />
                <YAxis stroke="#666" />
                <Tooltip />
                <Legend />
                <Bar
                  dataKey="donations"
                  fill="#dc2626"
                  radius={[8, 8, 0, 0]}
                  onClick={(data: any) => setSelectedMonth(data.month)}
                  style={{ cursor: 'pointer' }}
                />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {selectedMonth && (
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>Blood Type Breakdown: {selectedMonth}</CardTitle>
              <button
                onClick={() => setSelectedMonth(null)}
                className="text-xs text-gray-500 hover:text-red-600 transition-colors"
              >
                Clear Selection
              </button>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={analytics.monthlyBreakdown[selectedMonth]}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="group" stroke="#666" />
                  <YAxis stroke="#666" />
                  <Tooltip />
                  <Bar dataKey="donations" fill="#10b981" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        )}


        <Card>
          <CardHeader>
            <CardTitle>Current Stock (Units)</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>

              <BarChart data={analytics.bloodGroupUsage}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="group" stroke="#666" />
                <YAxis stroke="#666" />
                <Tooltip />
                <Bar dataKey="usage" fill="#10b981" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};
