import React from 'react';
import CheckoutPageComponent from '../../components/checkout/CheckoutPage';
import { Button } from '../../components/ui/button';
import { ArrowLeftIcon } from '@heroicons/react/24/outline';
import { useNavigate } from 'react-router-dom';

const CheckoutPage: React.FC = () => {
  const navigate = useNavigate();

  const handleBack = () => {
    navigate('/cart');
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="container mx-auto">
        <CheckoutPageComponent onBack={handleBack} />
      </div>
    </div>
  );
};

export default CheckoutPage;
