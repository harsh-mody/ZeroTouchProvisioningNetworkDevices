// Function to generate all valid words from a source string using English dictionary
function allValid(source) {
    // This is a placeholder implementation
    // In reality, this would use the English dictionary API to get valid words
    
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
