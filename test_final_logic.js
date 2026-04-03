// Test the final verification logic

function testFinalLogic(verificationResult, ticker) {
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
        console.log('  Ticker is valid (or we couldn\'t verify due to rate limiting/network error)');

        // Show warning if we couldn't verify properly
        if (verificationResult.rateLimited || verificationResult.networkError) {
            console.log(`  Would show: Unable to verify ticker "${ticker}" (${verificationResult.message}). Adding without verification. Please verify the ticker is correct.`);
        }

        // Use the name from verification if available
        if (verificationResult.name && verificationResult.name !== ticker) {
            console.log(`  Would use name: ${verificationResult.name}`);
        }

        console.log('  Would continue with addition');
    }
}

console.log('=== Test 1: Rate Limited (valid: true) ===');
testFinalLogic({
    valid: true,
    rateLimited: true,
    message: 'Yahoo Finance rate limited - ticker not verified'
}, '2513.HK');

console.log('\n=== Test 2: Network Error (valid: true) ===');
testFinalLogic({
    valid: true,
    networkError: true,
    message: 'Network/CORS error - ticker not verified'
}, '2513.HK');

console.log('\n=== Test 3: Valid Ticker with Name ===');
testFinalLogic({
    valid: true,
    name: 'Knowledge Atlas Group Limited',
    exchange: 'HKG',
    currency: 'HKD'
}, '2513.HK');

console.log('\n=== Test 4: Invalid Ticker (valid: false) ===');
testFinalLogic({
    valid: false,
    message: 'No chart data found for ticker'
}, 'INVALID');

console.log('\n=== Test 5: Rate Limited but valid: false (edge case) ===');
testFinalLogic({
    valid: false,
    rateLimited: true,
    message: 'Yahoo Finance rate limited'
}, '2513.HK');