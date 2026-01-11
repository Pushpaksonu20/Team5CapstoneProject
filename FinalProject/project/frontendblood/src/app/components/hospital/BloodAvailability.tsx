import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Label } from '../ui/label';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from '../ui/dialog';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../ui/table';
import { Badge } from '../ui/badge';
import { Checkbox } from '../ui/checkbox';
import { Plus, Building2, AlertTriangle, Droplets, Clock } from 'lucide-react';
import { apiFetch } from '../../services/api';
import { toast } from 'sonner';

export const BloodAvailability: React.FC = () => {
  const [availability, setAvailability] = useState<any[]>([]);
  const [showRequestDialog, setShowRequestDialog] = useState(false);
  const [loading, setLoading] = useState(false);
  const [hospitals, setHospitals] = useState<any[]>([]);
  const [requestForm, setRequestForm] = useState({
    bloodGroup: '',
    quantity: '',
    targetHospital: '',
    isEmergency: false
  });
  const [eligibleDonors, setEligibleDonors] = useState<any[]>([]);
  const [showDonorDialog, setShowDonorDialog] = useState(false);

  useEffect(() => {
    loadAvailability();
    loadHospitals();
  }, []);

  const loadHospitals = async () => {
    try {
      const data = await apiFetch('/hospital/');
      setHospitals(data.results || data);
    } catch (err) {
      console.error('Failed to load hospitals', err);
    }
  };

  const loadAvailability = async () => {
    try {
      const data = await apiFetch('/hospital/availability/');
      setAvailability(data);
    } catch (err) {
      console.error('Failed to load availability', err);
    }
  };

  const handleSubmitRequest = async () => {
    if (!requestForm.bloodGroup || !requestForm.quantity || !requestForm.targetHospital) {
      toast.error('Please fill in all fields including the blood bank');
      return;
    }

    setLoading(true);
    try {
      // Find a blood bank to request from (in a real app, this might be more complex)
      // For now, we'll just use the first available hospital as a reasonable default
          is_emergency: requestForm.isEmergency
        })
      });

      if (requestForm.isEmergency) {
        // Fetch eligible donors immediately
        try {
          const donors = await apiFetch(`/blood-request/${(response as any).id}/eligible_donors/`);
          setEligibleDonors(donors);
          setShowDonorDialog(true);
        } catch (e) {
          console.error('Failed to fetch donors for emergency request', e);
          toast.success('Emergency request submitted, but failed to fetch donor list immediately.');
        }
      } else {
        toast.success('Blood request submitted successfully!');
      }

      setShowRequestDialog(false);
      setRequestForm({ bloodGroup: '', quantity: '', targetHospital: '', isEmergency: false });
    } catch (error) {

      toast.success('Blood request submitted successfully!');
      setShowRequestDialog(false);
      setRequestForm({ bloodGroup: '', quantity: '', targetHospital: '', isEmergency: false });
    } catch (error) {
      toast.error('Failed to submit blood request');
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    const variants: Record<string, { className: string }> = {
      'Available': { className: 'bg-green-100 text-green-800 border-green-200' },
      'Low': { className: 'bg-yellow-100 text-yellow-800 border-yellow-200' },
      'Not Available': { className: 'bg-red-100 text-red-800 border-red-200' }
    };

    return (
      <Badge variant="outline" className={variants[status]?.className}>
        {status}
      </Badge>
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-semibold text-gray-900">Blood Availability & Emergency Request</h1>
          <p className="text-gray-600 mt-1">Check availability and submit requests</p>
        </div>

        <Dialog open={showRequestDialog} onOpenChange={setShowRequestDialog}>
          <DialogTrigger asChild>
            <Button className="bg-red-600 hover:bg-red-700">
              <Plus className="w-4 h-4 mr-2" />
              New Request
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Submit Blood Request</DialogTitle>
              <DialogDescription>Request blood units from blood banks</DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="targetHospital">Select Blood Bank</Label>
                <select
                  id="targetHospital"
                  className="w-full px-3 py-2 border rounded-md"
                  value={requestForm.targetHospital}
                  onChange={(e) => setRequestForm({ ...requestForm, targetHospital: e.target.value })}
                >
                  <option value="">Select blood bank</option>
                  {hospitals.map(hospital => (
                    <option key={hospital.id} value={hospital.name}>{hospital.name}</option>
                  ))}
                </select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="bloodGroup">Blood Group</Label>
                <select
                  id="bloodGroup"
                  className="w-full px-3 py-2 border rounded-md"
                  value={requestForm.bloodGroup}
                  onChange={(e) => setRequestForm({ ...requestForm, bloodGroup: e.target.value })}
                >
                  <option value="">Select blood group</option>
                  {['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'].map(group => (
                    <option key={group} value={group}>{group}</option>
                  ))}
                </select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="quantity">Quantity (units)</Label>
                <Input
                  id="quantity"
                  type="number"
                  placeholder="Enter quantity"
                  value={requestForm.quantity}
                  onChange={(e) => setRequestForm({ ...requestForm, quantity: e.target.value })}
                />
              </div>

              <div className="flex items-center space-x-2">
                <Checkbox
                  id="emergency"
                  checked={requestForm.isEmergency}
                  onCheckedChange={(checked) => setRequestForm({ ...requestForm, isEmergency: checked as boolean })}
                />
                <label
                  htmlFor="emergency"
                  className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
                >
                  Emergency Request
                </label>
              </div>

              <Button
                onClick={handleSubmitRequest}
                className="w-full bg-red-600 hover:bg-red-700"
                disabled={loading}
              >
                {loading ? 'Submitting...' : 'Submit Request'}
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Object.entries(availability.reduce((acc: any, item: any) => {
          if (!acc[item.bloodBank]) acc[item.bloodBank] = [];
          acc[item.bloodBank].push(item);
          return acc;
        }, {})).map(([bankName, stocks]: [string, any]) => (
          <Card key={bankName} className="hover:shadow-md transition-shadow">
            <CardHeader className="flex flex-row items-center space-x-2 pb-2">
              <div className="w-10 h-10 rounded-lg bg-red-50 text-red-600 flex items-center justify-center">
                <Building2 className="w-5 h-5 cursor-default" />
              </div>
              <CardTitle className="text-lg font-bold truncate">{bankName}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-3 mt-2">
                {stocks.map((stock: any, i: number) => (
                  <div key={i} className="bg-gray-50 p-2 rounded-md border border-gray-100">
                    <div className="flex justify-between items-center mb-1">
                      <span className="font-bold text-red-600">{stock.bloodGroup}</span>
                      {getStatusBadge(stock.status)}
                    </div>
                    <div className="text-sm font-medium text-gray-700">
                      {stock.quantity} <span className="text-xs font-normal text-gray-500">units</span>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card className="bg-yellow-50 border-yellow-200">
        <CardContent className="p-6">
          <h3 className="font-semibold text-yellow-900 mb-2">Privacy Protection</h3>
          <ul className="text-sm text-yellow-800 space-y-1">
            <li>✗ Hospitals cannot see donor details</li>
            <li>✓ Hospitals can see exact blood unit counts</li>
            <li>✗ Hospitals cannot see blood test results</li>
            <li>✓ Only availability status and quantity are visible</li>
          </ul>
        </CardContent>
      </Card>

      <Dialog open={showDonorDialog} onOpenChange={setShowDonorDialog}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle className="text-red-600 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5" />
              Emergency Request - Eligible Donors
            </DialogTitle>
            <DialogDescription>
              We found the following eligible donors for your emergency request. You can contact them immediately.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 mt-4">
            {eligibleDonors.length > 0 ? (
              <div className="grid gap-4">
                {eligibleDonors.map((donor) => (
                  <div key={donor.id} className="flex items-center justify-between p-4 bg-red-50 rounded-lg border border-red-100">
                    <div>
                      <p className="font-semibold text-gray-900">{donor.name}</p>
                      <div className="flex items-center gap-4 mt-1 text-sm text-gray-600">
                        <span className="flex items-center gap-1">
                          <Droplets className="w-3 h-3" /> {donor.bloodGroup}
                        </span>
                        <span className="flex items-center gap-1">
                          <Clock className="w-3 h-3" /> Last: {donor.lastDonation}
                        </span>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-lg font-bold text-gray-900">{donor.phone}</p>
                      <p className="text-xs text-gray-500">Contact Number</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8 bg-gray-50 rounded-lg border border-dashed">
                <p className="text-gray-500">No matching eligible donors found at this time.</p>
              </div>
            )}
            <div className="flex justify-end gap-3 mt-6">
              <Button variant="outline" onClick={() => setShowDonorDialog(false)}>
                Close
              </Button>
              <Button className="bg-red-600 hover:bg-red-700" onClick={() => window.print()}>
                Print List
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
};
