import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Label } from '../ui/label';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from '../ui/dialog';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../ui/table';
import { Badge } from '../ui/badge';
import { Plus } from 'lucide-react';
import { apiFetch } from '../../services/api';
import { toast } from 'sonner';

export const BloodInventory: React.FC = () => {
  const [inventory, setInventory] = useState<any[]>([]);
  const [showDialog, setShowDialog] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [currentItem, setCurrentItem] = useState({ id: '', bloodGroup: '', quantity: '', expiryDate: '', location: '' });

  useEffect(() => {
    loadInventory();
  }, []);

  const loadInventory = async () => {
    try {
      const data = await apiFetch('/appointment/inventory/');
      setInventory(data);
    } catch (error) {
      console.error('Failed to load inventory', error);
      toast.error('Failed to load blood inventory');
    }
  };

  const handleAddNew = () => {
    setIsEditing(false);
    setCurrentItem({ id: '', bloodGroup: '', quantity: '', expiryDate: '', location: '' });
    setShowDialog(true);
  };

  const handleEdit = (item: any) => {
    setIsEditing(true);
    setCurrentItem({ ...item });
    setShowDialog(true);
  };

  const handleSubmit = async () => {
    setLoading(true);
    try {
      if (isEditing) {
        await apiFetch('/appointment/update-inventory/', {
          method: 'POST',
          body: JSON.stringify(currentItem)
        });
        toast.success('Inventory item updated successfully!');
      } else {
        await apiFetch('/appointment/add-inventory/', {
          method: 'POST',
          body: JSON.stringify(currentItem)
        });
        toast.success('Inventory item added successfully!');
      }
      setShowDialog(false);
      loadInventory();
    } catch (error: any) {
      console.error('Failed to update inventory', error);
      toast.error(error.message || 'Failed to update inventory');
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    const variants: Record<string, { className: string }> = {
      'Normal': { className: 'bg-green-100 text-green-800 border-green-200' },
      'Low Stock': { className: 'bg-yellow-100 text-yellow-800 border-yellow-200' },
      'Expiring Soon': { className: 'bg-orange-100 text-orange-800 border-orange-200' },
      'Expired': { className: 'bg-red-100 text-red-800 border-red-200' }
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
          <h1 className="text-3xl font-semibold text-gray-900">Blood Inventory</h1>
          <p className="text-gray-600 mt-1">Manage blood stock and expiry dates</p>
        </div>

        <Dialog open={showDialog} onOpenChange={setShowDialog}>
          <DialogTrigger asChild>
            <Button className="bg-red-600 hover:bg-red-700" onClick={handleAddNew}>
              <Plus className="w-4 h-4 mr-2" />
              Add Inventory
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>{isEditing ? 'Edit Blood Inventory' : 'Add Blood Inventory'}</DialogTitle>
              <DialogDescription>{isEditing ? 'Update existing stock details' : 'Add new blood units to inventory'}</DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="bloodGroup">Blood Group</Label>
                <select
                  id="bloodGroup"
                  className="w-full px-3 py-2 border rounded-md"
                  value={currentItem.bloodGroup}
                  onChange={(e) => setCurrentItem({ ...currentItem, bloodGroup: e.target.value })}
                  disabled={isEditing} // Often we don't change blood group of an existing pack, but if strictly needed remove disabled. Keeping it editable is safer for "correction". Let's enable it.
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
                  value={currentItem.quantity}
                  onChange={(e) => setCurrentItem({ ...currentItem, quantity: e.target.value })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="expiryDate">Expiry Date</Label>
                <Input
                  id="expiryDate"
                  type="date"
                  value={currentItem.expiryDate}
                  onChange={(e) => setCurrentItem({ ...currentItem, expiryDate: e.target.value })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="location">Storage Location</Label>
                <Input
                  id="location"
                  type="text"
                  placeholder="e.g. Refrigerator 1"
                  value={currentItem.location}
                  onChange={(e) => setCurrentItem({ ...currentItem, location: e.target.value })}
                />
              </div>
              <Button onClick={handleSubmit} className="w-full bg-red-600 hover:bg-red-700" disabled={loading}>
                {loading ? 'Processing...' : (isEditing ? 'Update Inventory' : 'Add to Inventory')}
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Current Inventory</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Blood Group</TableHead>
                  <TableHead>Quantity (units)</TableHead>
                  <TableHead>Expiry Date</TableHead>
                  <TableHead>Storage Location</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {inventory.map((item) => (
                  <TableRow key={item.id}>
                    <TableCell className="font-medium text-lg">{item.bloodGroup}</TableCell>
                    <TableCell>{item.quantity}</TableCell>
                    <TableCell>{item.expiryDate}</TableCell>
                    <TableCell>{item.location || 'Not Assigned'}</TableCell>
                    <TableCell>{getStatusBadge(item.status)}</TableCell>
                    <TableCell>
                      <Button variant="outline" size="sm" onClick={() => handleEdit(item)}>
                        Edit
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
