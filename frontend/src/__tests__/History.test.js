// frontend/src/__tests__/History.test.js

import React from 'react';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import { MemoryRouter } from 'react-router-dom';

jest.mock('../apiService', () => ({
    getHistory: jest.fn(),
    deleteGraph: jest.fn(),
    downloadZip: jest.fn(),
    getGraphById: jest.fn(),
}));

import History from '../components/History';
import { getHistory, deleteGraph, downloadZip, getGraphById } from '../apiService';

const MOCK_HISTORY = [
    { id: 1, user: 'alice', title: 'Graph Alpha', created_at: '2025-03-01T10:00:00Z', graph_json: { data: [], layout: {} } },
    { id: 2, user: 'bob',   title: 'Graph Beta',  created_at: '2025-03-02T12:00:00Z', graph_json: { data: [], layout: {} } },
];

beforeEach(() => {
    jest.clearAllMocks();
    window.confirm = jest.fn(() => true);
    window.open = jest.fn();
    window.URL.createObjectURL = jest.fn(() => 'blob:fake-url');
    window.URL.revokeObjectURL = jest.fn();
});

const renderComponent = () => render(<MemoryRouter><History /></MemoryRouter>);

describe('History Component — rendu initial', () => {

    test('affiche un indicateur de chargement au démarrage', () => {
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
});

describe('History Component — modal affichage graphe (B2)', () => {

    const MOCK_GRAPH_DETAIL = {
        id: 1,
        user: 'alice',
        title: 'Graph Alpha',
        created_at: '2025-03-01T10:00:00Z',
        graph_json: { data: [], layout: {} },
        parameters: { Seeds: ['GeneA', 'GeneB'], Iterations: 3 },
    };

    beforeEach(() => {
        window.Plotly = {
            react: jest.fn(),
            purge: jest.fn(),
        };
    });

    test('clic sur view appelle getGraphById avec le bon id', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        getGraphById.mockResolvedValue(MOCK_GRAPH_DETAIL);
        renderComponent();

        await waitFor(() => screen.getByText('Graph Alpha'));
        fireEvent.click(document.querySelectorAll('.view-btn')[0]);

        await waitFor(() => {
            expect(getGraphById).toHaveBeenCalledWith(1);
        });
    });

    test('la modal s\'affiche après clic sur view', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        getGraphById.mockResolvedValue(MOCK_GRAPH_DETAIL);
        renderComponent();

        await waitFor(() => screen.getByText('Graph Alpha'));
        fireEvent.click(document.querySelectorAll('.view-btn')[0]);

        await waitFor(() => {
            expect(screen.getByTestId('graph-modal')).toBeInTheDocument();
        });
    });

    test('le titre du graphe s\'affiche dans la modal', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        getGraphById.mockResolvedValue(MOCK_GRAPH_DETAIL);
        renderComponent();

        await waitFor(() => screen.getByText('Graph Alpha'));
        fireEvent.click(document.querySelectorAll('.view-btn')[0]);

        await waitFor(() => {
            expect(screen.getByTestId('graph-modal')).toBeInTheDocument();
            expect(screen.getAllByText('Graph Alpha').length).toBeGreaterThan(0);
        });
    });

    test('fermeture de la modal au clic sur le bouton ✕', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        getGraphById.mockResolvedValue(MOCK_GRAPH_DETAIL);
        renderComponent();

        await waitFor(() => screen.getByText('Graph Alpha'));
        fireEvent.click(document.querySelectorAll('.view-btn')[0]);
        await waitFor(() => screen.getByTestId('graph-modal'));

        fireEvent.click(screen.getByLabelText('Fermer'));

        await waitFor(() => {
            expect(screen.queryByTestId('graph-modal')).not.toBeInTheDocument();
        });
    });

    test('les paramètres multi-seeds s\'affichent dans la modal', async () => {
        getHistory.mockResolvedValue(MOCK_HISTORY);
        getGraphById.mockResolvedValue(MOCK_GRAPH_DETAIL);
        renderComponent();

        await waitFor(() => screen.getByText('Graph Alpha'));
        fireEvent.click(document.querySelectorAll('.view-btn')[0]);

        await waitFor(() => {
            expect(screen.getByText(/GeneA/)).toBeInTheDocument();
            expect(screen.getByText(/GeneB/)).toBeInTheDocument();
        });
    });
});