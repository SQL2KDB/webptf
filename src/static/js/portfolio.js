// Portfolio Analysis Application

class PortfolioAnalyzer {
    constructor() {
        this.portfolio = new Map(); // ticker -> {name, weight}
        this.chart = null;
        this.currentData = null;
        this.selectedSearchResult = null;
        this.searchTimeout = null;

        this.init();
    }

    init() {
        this.bindEvents();
        this.updateSummary();
    }

    // Search methods
    async handleSearchInput(e) {
        const query = e.target.value.trim();

        if (!query || query.length < 2) {
            this.hideSearchResults();
            return;
        }

        // Clear previous timeout
        if (this.searchTimeout) {
            clearTimeout(this.searchTimeout);
        }

        // Debounce search
        this.searchTimeout = setTimeout(async () => {
            await this.performSearch(query);
        }, 300);
    }

    async performSearch(query) {
        try {
            const results = await this.searchAssets(query);
            this.displaySearchResults(results);
        } catch (error) {
            console.error('Search error:', error);
            this.hideSearchResults();
        }
    }

    async searchAssets(query) {
        // Use Yahoo Finance API for search
        // Note: In production, you might want to use a dedicated financial API
        // or implement server-side search to avoid CORS issues
        const url = `https://query1.finance.yahoo.com/v1/finance/search?q=${encodeURIComponent(query)}&quotesCount=10&newsCount=0`;

        try {
            const response = await fetch(url);
            const data = await response.json();

            if (data.quotes && data.quotes.length > 0) {
                return data.quotes
                    .filter(quote => quote.symbol && quote.shortname)
                    .map(quote => ({
                        ticker: quote.symbol,
                        name: quote.shortname,
                        exchange: quote.exchange || '',
                        type: quote.quoteType || ''
                    }));
            }
            return [];
        } catch (error) {
            console.error('Yahoo Finance search error:', error);

            // Fallback: Use a simple local search if Yahoo Finance fails
            return this.fallbackSearch(query);
        }
    }

    fallbackSearch(query) {
        // Simple fallback search using common assets
        const commonAssets = {
            'AAPL': 'Apple Inc.',
            'GOOGL': 'Alphabet Inc. (Google)',
            'MSFT': 'Microsoft Corporation',
            'AMZN': 'Amazon.com Inc.',
            'TSLA': 'Tesla Inc.',
            'META': 'Meta Platforms Inc.',
            'NVDA': 'NVIDIA Corporation',
            'JPM': 'JPMorgan Chase & Co.',
            'V': 'Visa Inc.',
            'JNJ': 'Johnson & Johnson',
            'WMT': 'Walmart Inc.',
            'PG': 'Procter & Gamble Co.',
            'DIS': 'The Walt Disney Company',
            'NFLX': 'Netflix Inc.',
            'BAC': 'Bank of America Corp',
            'XOM': 'Exxon Mobil Corporation',
            'SPY': 'SPDR S&P 500 ETF Trust',
            'QQQ': 'Invesco QQQ Trust',
            'UPRO': 'ProShares UltraPro S&P500',
            'TMF': 'Direxion Daily 20+ Year Treasury Bull 3X Shares'
        };

        const queryLower = query.toLowerCase();
        return Object.entries(commonAssets)
            .filter(([ticker, name]) =>
                ticker.toLowerCase().includes(queryLower) ||
                name.toLowerCase().includes(queryLower)
            )
            .map(([ticker, name]) => ({
                ticker: ticker,
                name: name,
                exchange: '',
                type: 'EQUITY'
            }))
            .slice(0, 10);
    }

    displaySearchResults(results) {
        const resultsContainer = document.getElementById('search-results');

        if (!results || results.length === 0) {
            resultsContainer.innerHTML = `
                <div class="search-result-item">
                    <span class="search-result-name">No results found</span>
                </div>
            `;
            resultsContainer.style.display = 'block';
            return;
        }

        let html = '';
        results.forEach((result, index) => {
            html += `
                <div class="search-result-item ${index === 0 ? 'active' : ''}"
                     data-ticker="${result.ticker}"
                     data-name="${result.name}"
                     onclick="portfolioAnalyzer.selectSearchResult(this)">
                    <span class="search-result-ticker">${result.ticker}</span>
                    <span class="search-result-name">${result.name}</span>
                </div>
            `;
        });

        resultsContainer.innerHTML = html;
        resultsContainer.style.display = 'block';

        // Store first result as selected by default
        if (results.length > 0) {
            this.selectedSearchResult = results[0];
        }
    }

    selectSearchResult(element) {
        // Update selected result
        const ticker = element.dataset.ticker;
        const name = element.dataset.name;
        this.selectedSearchResult = { ticker, name };

        // Update ticker input
        document.getElementById('custom-ticker').value = ticker;

        // Update search input with the full name
        document.getElementById('asset-search').value = name;

        // Hide results
        this.hideSearchResults();

        // Focus on ticker input for easy editing
        document.getElementById('custom-ticker').focus();
    }

    handleSearchKeydown(e) {
        const resultsContainer = document.getElementById('search-results');
        if (!resultsContainer || resultsContainer.style.display === 'none') {
            return;
        }

        const items = resultsContainer.querySelectorAll('.search-result-item');
        if (items.length === 0) return;

        let currentIndex = -1;
        items.forEach((item, index) => {
            if (item.classList.contains('active')) {
                currentIndex = index;
            }
        });

        switch (e.key) {
            case 'ArrowDown':
                e.preventDefault();
                if (currentIndex < items.length - 1) {
                    items[currentIndex].classList.remove('active');
                    items[currentIndex + 1].classList.add('active');
                    this.selectedSearchResult = {
                        ticker: items[currentIndex + 1].dataset.ticker,
                        name: items[currentIndex + 1].dataset.name
                    };
                }
                break;

            case 'ArrowUp':
                e.preventDefault();
                if (currentIndex > 0) {
                    items[currentIndex].classList.remove('active');
                    items[currentIndex - 1].classList.add('active');
                    this.selectedSearchResult = {
                        ticker: items[currentIndex - 1].dataset.ticker,
                        name: items[currentIndex - 1].dataset.name
                    };
                }
                break;

            case 'Enter':
                e.preventDefault();
                if (currentIndex >= 0) {
                    this.selectSearchResult(items[currentIndex]);
                }
                break;

            case 'Escape':
                this.hideSearchResults();
                break;
        }
    }

    hideSearchResults() {
        const resultsContainer = document.getElementById('search-results');
        if (resultsContainer) {
            resultsContainer.style.display = 'none';
            resultsContainer.innerHTML = '';
        }
    }

    bindEvents() {
        // Add custom asset button
        document.getElementById('add-custom-asset').addEventListener('click', () => this.addCustomAsset());

        // Quick add buttons
        document.querySelectorAll('.btn-tiny').forEach(button => {
            button.addEventListener('click', () => this.addQuickAsset(button));
        });

        // Analyze button
        document.getElementById('analyze-btn').addEventListener('click', () => this.analyzePortfolio());

        // Reset button
        document.getElementById('reset-btn').addEventListener('click', () => this.resetPortfolio());

        // Enter key for custom ticker input
        document.getElementById('custom-ticker').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.addCustomAsset();
        });

        // Search input events
        const searchInput = document.getElementById('asset-search');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => this.handleSearchInput(e));
            searchInput.addEventListener('keydown', (e) => this.handleSearchKeydown(e));
            searchInput.addEventListener('blur', () => {
                // Hide results after a short delay to allow click events
                setTimeout(() => this.hideSearchResults(), 200);
            });
        }

        // Click outside to close search results
        document.addEventListener('click', (e) => {
            const searchContainer = document.querySelector('.search-container');
            if (searchContainer && !searchContainer.contains(e.target)) {
                this.hideSearchResults();
            }
        });
    }

    addCustomAsset() {
        const tickerInput = document.getElementById('custom-ticker');
        const searchInput = document.getElementById('asset-search');
        const ticker = tickerInput.value.trim().toUpperCase();

        // Get the selected asset name from search or use ticker as fallback
        let name = ticker;
        const selectedResult = this.selectedSearchResult;

        if (selectedResult && selectedResult.ticker === ticker) {
            name = selectedResult.name;
        }

        if (!ticker) {
            this.showNotification('Please enter a ticker symbol', 'error');
            return;
        }

        if (this.portfolio.has(ticker)) {
            this.showNotification('Asset already in portfolio', 'warning');
            return;
        }

        // Calculate equal weight for all assets
        const equalWeight = 100 / (this.portfolio.size + 1);

        // Update existing assets to maintain equal weighting
        for (const data of this.portfolio.values()) {
            data.weight = equalWeight;
        }

        // Add new asset with equal weight
        this.portfolio.set(ticker, {
            name: name,
            weight: equalWeight
        });

        this.renderPortfolioList();
        this.updateSummary();

        // Clear inputs and search results
        tickerInput.value = '';
        searchInput.value = '';
        this.hideSearchResults();
        this.selectedSearchResult = null;
        tickerInput.focus();
    }

    addQuickAsset(button) {
        const ticker = button.dataset.ticker;
        const name = button.dataset.name;

        if (this.portfolio.has(ticker)) {
            this.showNotification('Asset already in portfolio', 'warning');
            return;
        }

        // Calculate equal weight for all assets
        const equalWeight = 100 / (this.portfolio.size + 1);

        // Update existing assets to maintain equal weighting
        for (const data of this.portfolio.values()) {
            data.weight = equalWeight;
        }

        // Add new asset with equal weight
        this.portfolio.set(ticker, {
            name: name,
            weight: equalWeight
        });

        this.renderPortfolioList();
        this.updateSummary();

        // Clear search input
        const searchInput = document.getElementById('asset-search');
        if (searchInput) {
            searchInput.value = '';
        }
        this.hideSearchResults();
        this.selectedSearchResult = null;
    }

    removeAsset(ticker) {
        this.portfolio.delete(ticker);

        // Recalculate equal weights if there are remaining assets
        if (this.portfolio.size > 0) {
            const equalWeight = 100 / this.portfolio.size;
            for (const data of this.portfolio.values()) {
                data.weight = equalWeight;
            }
        }

        this.renderPortfolioList();
        this.updateSummary();
    }

    updateWeight(ticker, weight) {
        if (this.portfolio.has(ticker)) {
            this.portfolio.get(ticker).weight = parseFloat(weight) || 0;
            this.updateSummary();
        }
    }

    renderPortfolioList() {
        const container = document.getElementById('portfolio-list');
        let tableBody = container.querySelector('.table-body');

        // If table-body doesn't exist (shouldn't happen with current HTML), create it
        if (!tableBody) {
            const tableHeader = container.querySelector('.table-header');
            tableBody = document.createElement('div');
            tableBody.className = 'table-body';
            if (tableHeader) {
                tableHeader.after(tableBody);
            } else {
                container.appendChild(tableBody);
            }
        }

        if (this.portfolio.size === 0) {
            tableBody.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-chart-pie"></i>
                    <p>No assets added yet. Add assets using the input above.</p>
                </div>
            `;
            return;
        }

        let rowsHtml = '';
        for (const [ticker, data] of this.portfolio.entries()) {
            rowsHtml += `
                <div class="table-row portfolio-item" data-ticker="${ticker}">
                    <div class="table-cell asset-ticker">${ticker}</div>
                    <div class="table-cell weight-control">
                        <input type="number"
                               value="${data.weight.toFixed(1)}"
                               min="0"
                               max="100"
                               step="0.1"
                               onchange="portfolioAnalyzer.updateWeight('${ticker}', this.value)"
                               oninput="portfolioAnalyzer.updateWeight('${ticker}', this.value)">
                        <span>%</span>
                    </div>
                    <div class="table-cell">
                        <button class="remove-asset" onclick="portfolioAnalyzer.removeAsset('${ticker}')">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                </div>
            `;
        }

        tableBody.innerHTML = rowsHtml;
    }

    updateSummary() {
        let totalWeight = 0;
        for (const data of this.portfolio.values()) {
            totalWeight += data.weight;
        }

        document.getElementById('total-weight').textContent = `${totalWeight.toFixed(1)}%`;
        document.getElementById('asset-count').textContent = this.portfolio.size;

        // Update button state
        const analyzeBtn = document.getElementById('analyze-btn');
        if (totalWeight !== 100) {
            analyzeBtn.disabled = true;
            analyzeBtn.title = 'Total weight must equal 100%';
        } else {
            analyzeBtn.disabled = false;
            analyzeBtn.title = 'Analyze portfolio performance';
        }
    }

    async analyzePortfolio() {
        // Validate inputs
        const startDate = document.getElementById('start-date').value;
        const endDate = document.getElementById('end-date').value;
        const initialInvestment = document.getElementById('initial-investment').value;
        const rebalanceFreq = document.querySelector('input[name="rebalance"]:checked').value;

        if (!startDate || !endDate) {
            this.showNotification('Please select a date range', 'error');
            return;
        }

        if (new Date(startDate) >= new Date(endDate)) {
            this.showNotification('Start date must be before end date', 'error');
            return;
        }

        // Prepare portfolio data
        const portfolioData = {};
        for (const [ticker, data] of this.portfolio.entries()) {
            portfolioData[ticker] = data.weight;
        }

        // Show loading
        const loading = document.getElementById('loading');
        loading.style.display = 'flex';

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    portfolio: portfolioData,
                    start_date: startDate,
                    end_date: endDate,
                    rebalance_freq: rebalanceFreq,
                    initial_investment: initialInvestment
                })
            });

            const data = await response.json();

            if (response.ok) {
                this.currentData = data;
                this.renderResults(data);
            } else {
                throw new Error(data.error || 'Analysis failed');
            }
        } catch (error) {
            this.showNotification(`Error: ${error.message}`, 'error');
            console.error('Analysis error:', error);
        } finally {
            loading.style.display = 'none';
        }
    }

    renderResults(data) {
        // Update metrics
        document.getElementById('total-return').textContent = `${data.metrics.total_return}%`;
        document.getElementById('annualized-return').textContent = `${data.metrics.annualized_return}%`;
        document.getElementById('volatility').textContent = `${data.metrics.volatility}%`;
        document.getElementById('sharpe-ratio').textContent = data.metrics.sharpe_ratio.toFixed(2);

        // Render chart
        this.renderChart(data);

        // Render current weights
        this.renderWeights(data.current_weights);

        // Render rebalance dates
        this.renderRebalanceDates(data.rebalance_dates);
    }

    renderChart(data) {
        const chartData = [{
            x: data.dates,
            y: data.values,
            type: 'scatter',
            mode: 'lines',
            name: 'Portfolio Value',
            line: {
                color: '#667eea',
                width: 3
            },
            hovertemplate: '<b>Date:</b> %{x}<br><b>Value:</b> $%{y:,.2f}<extra></extra>'
        }];

        const layout = {
            title: {
                text: 'Portfolio Performance',
                font: {
                    size: 18,
                    color: '#2d3748'
                }
            },
            xaxis: {
                title: 'Date',
                gridcolor: '#e2e8f0',
                showgrid: true
            },
            yaxis: {
                title: 'Portfolio Value ($)',
                gridcolor: '#e2e8f0',
                showgrid: true,
                tickformat: '$,.0f'
            },
            hovermode: 'x unified',
            plot_bgcolor: 'white',
            paper_bgcolor: 'white',
            margin: { t: 40, r: 30, b: 60, l: 60 },
            showlegend: false
        };

        const config = {
            responsive: true,
            displayModeBar: true,
            displaylogo: false,
            modeBarButtonsToRemove: ['pan2d', 'select2d', 'lasso2d', 'autoScale2d']
        };

        Plotly.newPlot('performance-chart', chartData, layout, config);

        // Add custom hover tooltip
        this.setupChartHover();
    }

    setupChartHover() {
        const chart = document.getElementById('performance-chart');
        const tooltip = document.getElementById('chart-tooltip');

        chart.on('plotly_hover', (eventData) => {
            if (eventData.points && eventData.points.length > 0) {
                const point = eventData.points[0];
                const x = point.x;
                const y = point.y;

                tooltip.innerHTML = `
                    <div><strong>Date:</strong> ${x}</div>
                    <div><strong>Value:</strong> $${y.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</div>
                `;

                // Position tooltip near cursor
                const hoverX = eventData.event.clientX;
                const hoverY = eventData.event.clientY;

                tooltip.style.left = (hoverX + 15) + 'px';
                tooltip.style.top = (hoverY - 50) + 'px';
                tooltip.style.display = 'block';
            }
        });

        chart.on('plotly_unhover', () => {
            tooltip.style.display = 'none';
        });

        // Also hide tooltip when mouse leaves chart area
        chart.addEventListener('mouseleave', () => {
            tooltip.style.display = 'none';
        });
    }

    renderWeights(weights) {
        const container = document.getElementById('weights-container');

        if (!weights || Object.keys(weights).length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-info-circle"></i>
                    <p>Run analysis to see current portfolio weights</p>
                </div>
            `;
            return;
        }

        let html = '';
        for (const [ticker, weight] of Object.entries(weights)) {
            const assetName = assets[ticker] || ticker;
            html += `
                <div class="weight-badge">
                    <div class="ticker">${ticker}</div>
                    <div class="weight">${weight}%</div>
                    <div class="name">${assetName}</div>
                </div>
            `;
        }

        container.innerHTML = html;
    }

    renderRebalanceDates(dates) {
        const container = document.getElementById('rebalance-dates');

        if (!dates || dates.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-info-circle"></i>
                    <p>Run analysis to see rebalance dates</p>
                </div>
            `;
            return;
        }

        let html = '';
        dates.forEach(date => {
            const dateStr = new Date(date).toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'short',
                day: 'numeric'
            });
            html += `<span class="date-badge">${dateStr}</span>`;
        });

        container.innerHTML = html;
    }

    resetPortfolio() {
        if (confirm('Are you sure you want to reset the portfolio? This will remove all assets.')) {
            this.portfolio.clear();
            this.renderPortfolioList();
            this.updateSummary();

            // Clear results
            document.getElementById('performance-chart').innerHTML = '';
            document.getElementById('weights-container').innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-info-circle"></i>
                    <p>Run analysis to see current portfolio weights</p>
                </div>
            `;
            document.getElementById('rebalance-dates').innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-info-circle"></i>
                    <p>Run analysis to see rebalance dates</p>
                </div>
            `;

            // Reset metrics
            document.getElementById('total-return').textContent = '0.00%';
            document.getElementById('annualized-return').textContent = '0.00%';
            document.getElementById('volatility').textContent = '0.00%';
            document.getElementById('sharpe-ratio').textContent = '0.00';

            this.showNotification('Portfolio reset successfully', 'success');
        }
    }

    showHelp() {
        alert(`Portfolio Analyzer Help:

1. ADD ASSETS: Select assets from the dropdown and click "Add"
2. SET WEIGHTS: Adjust weights for each asset (must total 100%)
3. CONFIGURE: Set date range, initial investment, and rebalancing frequency
4. ANALYZE: Click "Analyze Portfolio" to see performance
5. INTERACT: Hover over the chart to see portfolio values at specific dates

Note: Data is fetched from Yahoo Finance. Analysis includes:
- Total and annualized returns
- Portfolio volatility
- Sharpe ratio
- Current weights after market movements
- Rebalance schedule`);
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <i class="fas fa-${type === 'error' ? 'exclamation-circle' : type === 'warning' ? 'exclamation-triangle' : 'check-circle'}"></i>
            <span>${message}</span>
        `;

        // Add styles
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'error' ? '#fed7d7' : type === 'warning' ? '#feebc8' : '#c6f6d5'};
            color: ${type === 'error' ? '#9b2c2c' : type === 'warning' ? '#9c4221' : '#276749'};
            padding: 12px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            display: flex;
            align-items: center;
            gap: 10px;
            z-index: 10000;
            animation: slideIn 0.3s ease;
        `;

        document.body.appendChild(notification);

        // Remove after 5 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }, 5000);

        // Add CSS animations
        if (!document.getElementById('notification-styles')) {
            const style = document.createElement('style');
            style.id = 'notification-styles';
            style.textContent = `
                @keyframes slideIn {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
                @keyframes slideOut {
                    from { transform: translateX(0); opacity: 1; }
                    to { transform: translateX(100%); opacity: 0; }
                }
            `;
            document.head.appendChild(style);
        }
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.portfolioAnalyzer = new PortfolioAnalyzer();

    // Set default dates (already set in template, but ensure they're correct)
    const startDateInput = document.getElementById('start-date');
    const endDateInput = document.getElementById('end-date');

    // Only set if not already set by template
    if (!startDateInput.value) {
        const today = new Date();
        const oneYearAgo = new Date();
        oneYearAgo.setFullYear(today.getFullYear() - 1);

        startDateInput.value = oneYearAgo.toISOString().split('T')[0];
        endDateInput.value = today.toISOString().split('T')[0];
    }
});