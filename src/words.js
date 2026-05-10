
const fetch = require('node-fetch');

// Function to generate all valid words from a source string using English dictionary
async function allValid(source) {
    const url = `https://api.datamuse.com/words?sp=${source}&mp=n&sort=d`;
    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Network response was not ok');
        const data = await response.json();
        
        // Extract the valid words from the API response
        return data.map(item => item.word);
        
    } catch (error) {
        console.error('Error fetching valid words:', error);
        return [];
    }
}

// Export the function if needed by other files
module.exports = { allValid };
