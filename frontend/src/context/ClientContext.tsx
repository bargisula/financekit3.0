import React, { createContext, useContext, useState, ReactNode } from 'react';
import { ClientResponse } from '../api/calcApi';

interface ClientContextType {
  selectedClient: ClientResponse | null;
  setSelectedClient: (client: ClientResponse | null) => void;
}

const ClientContext = createContext<ClientContextType | undefined>(undefined);

export const ClientProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [selectedClient, setSelectedClient] = useState<ClientResponse | null>(null);

  return (
    <ClientContext.Provider value={{ selectedClient, setSelectedClient }}>
      {children}
    </ClientContext.Provider>
  );
};

export const useClient = () => {
  const context = useContext(ClientContext);
  if (context === undefined) {
    throw new Error('useClient must be used within a ClientProvider');
  }
  return context;
};
