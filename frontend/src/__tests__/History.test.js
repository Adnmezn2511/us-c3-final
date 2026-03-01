// frontend/src/__tests__/History.test.js
import React from 'react';
import { render, screen, waitFor, fireEvent, act } from '@testing-library/react';
import '@testing-library/jest-dom';
import { MemoryRouter } from 'react-router-dom';
import History from '../components/History';

// ── Mock apiService ──────────────────────────────────────────────────────────
// History.jsx utilise getHistory, deleteGraph, downloadZip depuis apiService
// Il ne faut PAS mocker fetch directement — il faut mocker apiService.
jest.mock('../apiService', () => ({
    getHistory: jest.fn(),
    deleteGraph: jest.fn(),
    downloadZip: jest.fn(),
}));
import { getHistory, deleteGraph, downloadZip } from '../apiService';

// ── Données de test ──────────────────────────────────────────────────────────
const MOCK_HISTORY = [
    {
        id: 1,
        user: 'alice',
        title: 'Graph Alpha',
        created_at: '2025-03-01T10:00:00Z',
        graph_json: { data: [], layout: {} },
    },
    {
        id: 2,
        user: 'bob',
        title: 'Graph Beta',
        created_at: '2025-03-02T12:00:00Z',
        graph_json: { data: [], layout: {} },
    },
];

// ── Setup ────────────────────────────────────────────────────────────────────
beforeEach(() => {
    jest.clearAllMocks();
    window.confirm = jest.fn(() => true);
    window.open = jest.fn();
    window.URL.createObjectURL = jest.fn(() => 'blob:fake-url');
    window.URL.revokeObjectURL = jest.fn();
});

// ── Helper ───────────────────────────────────────────────────────────────────
const renderComponent = () =>
    render(<MemoryRouter><History /></MemoryRouter>);

// ── Tests : rendu initial ────────────────────────────────────────────────────
describe('History Component — rendu initial', () => {

    test('affiche un indicateur de chargement au démarrage', () => {
        // getHistory ne résout pas immédiatement → loading reste true
        getHistory.mockReturnValue(new Promise(() => {}));
        renderComponent();
        expect(screen.getByText(/loading/i)).toBeInTheDocument();
    });

    test('affiche les entrées après chargement', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        renderComponent();
        await waitFor(() => {
            expect(screen.getByText('Graph Alpha')).toBeInTheDocument();
            expect(screen.getByText('Graph Beta')).toBeInTheDocument();
        });
    });

    test('affiche "No history available" si liste vide', async () => {
        getHistory.mockResolvedValue([]);
        renderComponent();
        await waitFor(() => {
            expect(screen.getByText(/no history available/i)).toBeInTheDocument();
        });
    });

    test('affiche un message d\'erreur si getHistory échoue', async () => {
        getHistory.mockRejectedValue(new Error('Network error'));
        renderComponent();
        await waitFor(() => {
            expect(screen.getByText(/error/i)).toBeInTheDocument();
        });
    });

    test('affiche les colonnes ID, User, Title, Date, Actions', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        renderComponent();
        await waitFor(() => screen.getByText('Graph Alpha'));
        expect(screen.getByText(/ID/i)).toBeInTheDocument();
        expect(screen.getByText(/User/i)).toBeInTheDocument();
        expect(screen.getByText(/Title/i)).toBeInTheDocument();
        expect(screen.getByText(/Date/i)).toBeInTheDocument();
    });
});

// ── Tests : actions ──────────────────────────────────────────────────────────
describe('History Component — actions', () => {

    test('clic sur delete appelle deleteGraph avec l\'id correct', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        deleteGraph.mockResolvedValue({});

        renderComponent();
        await waitFor(() => screen.getByText('Graph Alpha'));

        const deleteBtns = document.querySelectorAll('.delete-btn');
        fireEvent.click(deleteBtns[0]);

        await waitFor(() => {
            expect(deleteGraph).toHaveBeenCalledWith(1);
        });
    });

    test('clic sur view ouvre une nouvelle fenêtre', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        renderComponent();
        await waitFor(() => screen.getByText('Graph Alpha'));

        const viewBtns = document.querySelectorAll('.view-btn');
        fireEvent.click(viewBtns[0]);

        expect(window.open).toHaveBeenCalled();
    });

    test('clic sur download appelle downloadZip avec l\'id correct', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        downloadZip.mockResolvedValue(undefined);

        renderComponent();
        await waitFor(() => screen.getByText('Graph Alpha'));

        const downloadBtns = document.querySelectorAll('.download-btn');
        fireEvent.click(downloadBtns[0]);

        await waitFor(() => {
            expect(downloadZip).toHaveBeenCalledWith(1);
        });
    });

    test('supprimer une entrée la retire de la liste', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        deleteGraph.mockResolvedValue({});

        renderComponent();
        await waitFor(() => screen.getByText('Graph Alpha'));

        const deleteBtns = document.querySelectorAll('.delete-btn');
        await act(async () => {
            fireEvent.click(deleteBtns[0]);
        });

        await waitFor(() => {
            expect(screen.queryByText('Graph Alpha')).not.toBeInTheDocument();
        });
    });
});