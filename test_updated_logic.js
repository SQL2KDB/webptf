// Test the updated verification logic

// Test 1: Rate limited response (status 429)
const rateLimitedResult = {
    valid: true,
    rateLimited: true,
    message: 'Yahoo Finance rate limited - ticker not verified'
};

// Test 2: Network/CORS error
const networkErrorResult = {
    valid: true,
    networkError: true,
    message: 'Network/CORS error - ticker not verified'
};

// Test 3: Invalid ticker (not found)
const invalidResult = {
    valid: false,
    message: 'No chart data found for ticker'
};

// Test 4: CORS error from catch block
const corsErrorResult = {
    valid: true,
    networkError: true,
    message: 'Network/CORS error - ticker not verified'
};

function testLogic(verificationResult, ticker) {
    console.log(`\nTesting with ticker: ${ticker}`);
    console.log('Verification result:', verificationResult);

    if (!verificationResult.valid) {
        console.log('Entered: if (!verificationResult.valid)');
        // Check if it's rate limited or network error - if so, allow with warning
        if (verificationResult.rateLimited || verificationResult.networkError) {
            console.log('  Inside: if (verificationResult.rateLimited || verificationResult.networkError)');
            console.log(`  Would show: Unable to verify ticker "${ticker}" (${verificationResult.message}). Adding without verification. Please verify the ticker is correct.`);
            console.log('  Would continue with manual entry');
        } else {
            console.log('  Inside: else (not rate limited or network error)');
            console.log(`  Would show: Could not verify ticker "${ticker}". ${verificationResult.message}`);
            console.log('  Would return (block addition)');
        }
    } else {
        console.log('Entered: else (verificationResult.valid is true)');
        console.log('  Ticker is valid, would continue with addition');
        if (verificationResult.name && verificationResult.name !== ticker) {
            console.log(`  Would use name: ${verificationResult.name}`);
        }
    }
}

console.log('=== Test 1: Rate Limited ===');
testLogic(rateLimitedResult, '2513.HK');

console.log('=== Test 2: Network Error (status 0) ===');
testLogic(networkErrorResult, '2513.HK');

console.log('=== Test 3: Invalid Ticker ===');
testLogic(invalidResult, 'INVALID');

console.log('=== Test 4: CORS Error (from catch) ===');
testLogic(corsErrorResult, '2513.HK');