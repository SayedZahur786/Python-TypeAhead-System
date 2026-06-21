import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import App from './App';

vi.mock('./api', () => ({
  fetchSuggestions: vi.fn(),
  submitSearch: vi.fn(),
  fetchTrending: vi.fn(),
}));

import { fetchSuggestions, submitSearch } from './api';

describe('SearchTypeahead', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(fetchSuggestions).mockResolvedValue([
      { query: 'iphone 15', score: 1000 },
      { query: 'iphone charger', score: 500 },
    ]);
    vi.mocked(submitSearch).mockResolvedValue(undefined);
  });

  it('renders search input and button', () => {
    render(<App />);
    expect(screen.getByLabelText('Search input')).toBeInTheDocument();
    expect(screen.getByText('Search')).toBeInTheDocument();
  });

  it('shows loading state while fetching', async () => {
    vi.mocked(fetchSuggestions).mockImplementation(
      () => new Promise((resolve) => setTimeout(() => resolve([]), 500))
    );
    render(<App />);
    const input = screen.getByLabelText('Search input');
    fireEvent.change(input, { target: { value: 'iphone' } });
    await waitFor(() => {
      expect(screen.getByText('Loading suggestions...')).toBeInTheDocument();
    });
  });

  it('displays suggestions after debounce', async () => {
    render(<App />);
    const input = screen.getByLabelText('Search input');
    fireEvent.change(input, { target: { value: 'iphone' } });
    await waitFor(
      () => {
        expect(screen.getByText('iphone 15')).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
  });

  it('shows error state on API failure', async () => {
    vi.mocked(fetchSuggestions).mockRejectedValue(new Error('Network error'));
    render(<App />);
    const input = screen.getByLabelText('Search input');
    fireEvent.change(input, { target: { value: 'test' } });
    await waitFor(
      () => {
        expect(screen.getByRole('alert')).toHaveTextContent('Network error');
      },
      { timeout: 1000 }
    );
  });

  it('submits search on button click', async () => {
    render(<App />);
    const input = screen.getByLabelText('Search input');
    fireEvent.change(input, { target: { value: 'iphone' } });
    await waitFor(() => expect(screen.getByText('iphone 15')).toBeInTheDocument());
    fireEvent.click(screen.getByText('Search'));
    expect(submitSearch).toHaveBeenCalledWith('iphone');
  });

  it('disables search button when input is empty', () => {
    render(<App />);
    expect(screen.getByText('Search')).toBeDisabled();
  });
});
