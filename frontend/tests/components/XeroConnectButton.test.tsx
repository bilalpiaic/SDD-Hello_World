/**
 * XeroConnectButton Component Tests
 * 
 * Tests for the Xero connection button component.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import XeroConnectButton from '@/components/auth/XeroConnectButton';
import * as xeroProvider from '@/lib/xero-provider';

// Mock xero provider
vi.mock('@/lib/xero-provider', () => ({
  connectToXero: vi.fn(),
  disconnectFromXero: vi.fn(),
  checkConnectionStatus: vi.fn(),
}));

describe('XeroConnectButton', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    
    // Default mock: not connected
    vi.mocked(xeroProvider.checkConnectionStatus).mockResolvedValue({
      connected: false,
    });
  });
  
  it('renders connect button when not connected', async () => {
    render(<XeroConnectButton />);
    
    await waitFor(() => {
      const button = screen.getByRole('button', { name: /connect to xero/i });
      expect(button).toBeDefined();
    });
  });
  
  it('shows disconnect button when connected', async () => {
    vi.mocked(xeroProvider.checkConnectionStatus).mockResolvedValue({
      connected: true,
      organizationName: 'Test Org',
    });
    
    render(<XeroConnectButton />);
    
    await waitFor(() => {
      expect(screen.getByText('Connected to Xero')).toBeDefined();
      expect(screen.getByText('Test Org')).toBeDefined();
      const button = screen.getByRole('button', { name: /disconnect/i });
      expect(button).toBeDefined();
    });
  });
  
  it('calls connectToXero when connect button is clicked', async () => {
    const mockConnect = vi.mocked(xeroProvider.connectToXero);
    mockConnect.mockResolvedValue(true);
    
    render(<XeroConnectButton />);
    
    await waitFor(() => {
      const button = screen.getByRole('button', { name: /connect to xero/i });
      fireEvent.click(button);
    });
    
    await waitFor(() => {
      expect(mockConnect).toHaveBeenCalled();
    });
  });
  
  it('shows loading state during connection', async () => {
    const mockConnect = vi.mocked(xeroProvider.connectToXero);
    mockConnect.mockImplementation(() => new Promise(() => {})); // Never resolves
    
    render(<XeroConnectButton />);
    
    await waitFor(() => {
      const button = screen.getByRole('button');
      fireEvent.click(button);
    });
    
    await waitFor(() => {
      expect(screen.getByText(/connecting.../i)).toBeDefined();
    });
  });
  
  it('calls disconnectFromXero when disconnect button is clicked', async () => {
    // Mock window.confirm
    const mockConfirm = vi.spyOn(window, 'confirm').mockReturnValue(true);
    
    vi.mocked(xeroProvider.checkConnectionStatus).mockResolvedValue({
      connected: true,
      organizationName: 'Test Org',
    });
    
    const mockDisconnect = vi.mocked(xeroProvider.disconnectFromXero);
    mockDisconnect.mockResolvedValue(undefined);
    
    render(<XeroConnectButton />);
    
    await waitFor(() => {
      const button = screen.getByRole('button', { name: /disconnect/i });
      fireEvent.click(button);
    });
    
    await waitFor(() => {
      expect(mockConfirm).toHaveBeenCalled();
      expect(mockDisconnect).toHaveBeenCalled();
    });
    
    mockConfirm.mockRestore();
  });
  
  it('does not disconnect if user cancels confirmation', async () => {
    const mockConfirm = vi.spyOn(window, 'confirm').mockReturnValue(false);
    
    vi.mocked(xeroProvider.checkConnectionStatus).mockResolvedValue({
      connected: true,
    });
    
    const mockDisconnect = vi.mocked(xeroProvider.disconnectFromXero);
    
    render(<XeroConnectButton />);
    
    await waitFor(() => {
      const button = screen.getByRole('button', { name: /disconnect/i });
      fireEvent.click(button);
    });
    
    await waitFor(() => {
      expect(mockDisconnect).not.toHaveBeenCalled();
    });
    
    mockConfirm.mockRestore();
  });
  
  it('displays error message on connection failure', async () => {
    const mockConnect = vi.mocked(xeroProvider.connectToXero);
    mockConnect.mockRejectedValue(new Error('Connection failed'));
    
    render(<XeroConnectButton />);
    
    await waitFor(() => {
      const button = screen.getByRole('button');
      fireEvent.click(button);
    });
    
    await waitFor(() => {
      expect(screen.getByText('Connection failed')).toBeDefined();
    });
  });
  
  it('calls onConnectionChange callback when status changes', async () => {
    const onConnectionChange = vi.fn();
    
    vi.mocked(xeroProvider.checkConnectionStatus).mockResolvedValue({
      connected: true,
    });
    
    render(<XeroConnectButton onConnectionChange={onConnectionChange} />);
    
    await waitFor(() => {
      expect(onConnectionChange).toHaveBeenCalledWith(true);
    });
  });
  
  it('displays organization name when connected', async () => {
    vi.mocked(xeroProvider.checkConnectionStatus).mockResolvedValue({
      connected: true,
      organizationName: 'Acme Corporation',
    });
    
    render(<XeroConnectButton />);
    
    await waitFor(() => {
      expect(screen.getByText('Acme Corporation')).toBeDefined();
    });
  });
  
  it('applies custom className', async () => {
    const { container } = render(<XeroConnectButton className="custom-class" />);
    
    await waitFor(() => {
      const wrapper = container.querySelector('.custom-class');
      expect(wrapper).toBeDefined();
    });
  });
});
