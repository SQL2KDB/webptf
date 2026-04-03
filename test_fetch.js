// Test the fetch API behavior with Yahoo Finance

async function testFetch() {
    const ticker = '2513.HK';
    const url = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(ticker)}?interval=1d&range=1d`;

    console.log('Testing fetch for:', ticker);
    console.log('URL:', url);

    try {
        const response = await fetch(url);
        console.log('Response status:', response.status);
        console.log('Response ok:', response.ok);
        console.log('Response headers:', Object.fromEntries(response.headers.entries()));

        if (response.status === 429) {
            console.log('Got 429 status - returning rate limited result');
            return { valid: true, rateLimited: true, message: 'Yahoo Finance rate limited - ticker not verified' };
        }

        if (!response.ok) {
            console.log('Response not ok - returning invalid result');
            return { valid: false, message: `Yahoo Finance returned status ${response.status}` };
        }

        console.log('Trying to parse JSON...');
        const data = await response.json();
        console.log('Parsed JSON successfully');
        console.log('Data:', JSON.stringify(data, null, 2).substring(0, 500));

        // Check if we got valid chart data
        if (data.chart && data.chart.result && data.chart.result.length > 0) {
            const result = data.chart.result[0];
            if (result.meta && result.meta.symbol === ticker) {
                console.log('Valid ticker found!');
                return {
                    valid: true,
                    name: result.meta.longName || result.meta.shortName || ticker,
                    exchange: result.meta.exchangeName || '',
                    currency: result.meta.currency || 'USD'
                };
            }
        }

        console.log('No valid chart data found');
        return { valid: false, message: 'No chart data found for ticker' };

    } catch (error) {
        console.error('Caught error:', error);
        console.error('Error name:', error.name);
        console.error('Error message:', error.message);
        console.error('Error stack:', error.stack);
        return { valid: false, message: `Error: ${error.message}` };
    }
}

// Run the test
testFetch().then(result => {
    console.log('\n=== Final Result ===');
    console.log(JSON.stringify(result, null, 2));
}).catch(err => {
    console.error('Test failed:', err);
});