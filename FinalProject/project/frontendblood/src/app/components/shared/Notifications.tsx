import React, { useState, useEffect } from 'react';
import { Card, CardContent } from '../ui/card';
import { Badge } from '../ui/badge';
import { Bell, CheckCircle, Info, AlertCircle } from 'lucide-react';
import { apiFetch } from '../../services/api';

import { Button } from '../ui/button';

export const Notifications: React.FC = () => {
  const [notifications, setNotifications] = useState<any[]>([]);

  useEffect(() => {
    loadNotifications();
  }, []);

  const loadNotifications = async () => {
    try {
      const data = await apiFetch('/notification/');
      setNotifications(data.results || data);
    } catch (error) {
      console.error('Failed to load notifications', error);
    }
  };

  const markAllRead = async () => {
    try {
      await apiFetch('/notification/mark_all_read/', { method: 'POST' });
      loadNotifications();
    } catch (error) {
      console.error('Failed to mark all as read', error);
    }
  };

  const getIcon = (type: string) => {
    switch (type) {
      case 'success':
        return <CheckCircle className="w-5 h-5 text-green-600" />;
      case 'info':
        return <Info className="w-5 h-5 text-blue-600" />;
      case 'warning':
      case 'error':
      case 'alert':
        return <AlertCircle className="w-5 h-5 text-red-600" />;
      default:
        return <Bell className="w-5 h-5 text-gray-600" />;
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold text-gray-900">Notifications</h1>
        <div className="flex justify-between items-center mt-1">
          <p className="text-gray-600">Your personal updates and alerts</p>
          {notifications.some(n => !n.is_read) && (
            <Button variant="outline" size="sm" onClick={markAllRead}>
              Mark all as read
            </Button>
          )}
        </div>
      </div>

      <div className="space-y-3">
        {notifications.length === 0 && (
          <p className="text-gray-500 text-center py-8">No new notifications</p>
        )}
        {notifications.map((notification) => (
          <Card key={notification.id} className={notification.is_read ? '' : 'border-red-200 bg-red-50'}>
            <CardContent className="flex items-start gap-4 p-4">
              <div className="mt-1">{getIcon(notification.type)}</div>
              <div className="flex-1">
                <p className="font-semibold text-gray-900">{notification.title}</p>
                <p className="text-gray-700">{notification.message}</p>
                <p className="text-xs text-gray-500 mt-1">
                  {new Date(notification.created_at).toLocaleDateString()} {new Date(notification.created_at).toLocaleTimeString()}
                </p>
              </div>
              {!notification.is_read && (
                <Badge variant="outline" className="border-red-600 text-red-600">New</Badge>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      <Card className="bg-blue-50 border-blue-200">
        <CardContent className="p-6">
          <p className="text-sm text-blue-800">
            <strong>Privacy:</strong> Only you can see your notifications.
          </p>
        </CardContent>
      </Card>
    </div>
  );
};
