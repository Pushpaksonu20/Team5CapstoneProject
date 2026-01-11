import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Label } from '../ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Input } from '../ui/input';
import { mockBloodBanks, mockApi } from '../../services/mockApi';
import { toast } from 'sonner';
import { useNavigate } from 'react-router-dom';
import { Calendar, Clock, MapPin } from 'lucide-react';

export const BookAppointment: React.FC = () => {
    const navigate = useNavigate();
    const [loading, setLoading] = useState(false);
    const [formData, setFormData] = useState({
        bloodBankId: '',
        date: '',
        time: ''
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);

        try {
            const selectedBank = mockBloodBanks.find(b => b.id === formData.bloodBankId);

            await mockApi.bookAppointment({
                ...formData,
                donorId: 'current-user-id', // In real app, get from AuthContext
                bloodBankName: selectedBank?.name
            });

            toast.success('Appointment booked successfully!');
            navigate('/dashboard');
        } catch (error) {
            toast.error('Failed to book appointment.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-2xl mx-auto space-y-6">
            <div>
                <h1 className="text-3xl font-semibold text-gray-900">Book Appointment</h1>
                <p className="text-gray-600 mt-1">Schedule your blood donation visit</p>
            </div>

            <Card>
                <CardHeader>
                    <CardTitle>Appointment Details</CardTitle>
                    <CardDescription>Select a blood bank and preferred time</CardDescription>
                </CardHeader>
                <CardContent>
                    <form onSubmit={handleSubmit} className="space-y-6">
                        <div className="space-y-2">
                            <Label>Blood Bank Center</Label>
                            <Select
                                value={formData.bloodBankId}
                                onValueChange={(value) => setFormData(prev => ({ ...prev, bloodBankId: value }))}
                            >
                                <SelectTrigger>
                                    <SelectValue placeholder="Select a blood bank" />
                                </SelectTrigger>
                                <SelectContent>
                                    {mockBloodBanks.map(bank => (
                                        <SelectItem key={bank.id} value={bank.id}>
                                            <div className="flex items-center">
                                                <MapPin className="w-4 h-4 mr-2 text-gray-500" />
                                                <span>{bank.name}</span>
                                                <span className="ml-2 text-gray-400 text-sm">({bank.location})</span>
                                            </div>
                                        </SelectItem>
                                    ))}
                                </SelectContent>
                            </Select>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            <div className="space-y-2">
                                <Label>Date</Label>
                                <div className="relative">
                                    <Input
                                        type="date"
                                        value={formData.date}
                                        onChange={(e) => setFormData(prev => ({ ...prev, date: e.target.value }))}
                                        required
                                        min={new Date().toISOString().split('T')[0]} // Disable past dates
                                    />
                                    <Calendar className="absolute right-3 top-2.5 h-4 w-4 text-gray-500 pointer-events-none" />
                                </div>
                            </div>

                            <div className="space-y-2">
                                <Label>Time</Label>
                                <div className="relative">
                                    <Input
                                        type="time"
                                        value={formData.time}
                                        onChange={(e) => setFormData(prev => ({ ...prev, time: e.target.value }))}
                                        required
                                    />
                                    <Clock className="absolute right-3 top-2.5 h-4 w-4 text-gray-500 pointer-events-none" />
                                </div>
                            </div>
                        </div>

                        <div className="flex flex-col gap-4 pt-4">
                            <Button
                                type="submit"
                                className="w-full bg-red-600 hover:bg-red-700"
                                disabled={loading || !formData.bloodBankId || !formData.date || !formData.time}
                            >
                                {loading ? 'Booking...' : 'Confirm Appointment'}
                            </Button>
                            <Button
                                type="button"
                                variant="outline"
                                className="w-full"
                                onClick={() => navigate('/dashboard')}
                            >
                                Cancel
                            </Button>
                        </div>
                    </form>
                </CardContent>
            </Card>
        </div>
    );
};
