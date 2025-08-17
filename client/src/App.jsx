import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [posts, setPosts] = useState([])
  const [serviceName, setServiceName] = useState('')
  const [content, setContent] = useState('')
  const [statusLevel, setStatusLevel] = useState('INFO')

  // --- Update with URLs from your 'minikube service' commands ---
  const POST_SERVICE_URL = 'http://127.0.0.1:8001';
  const FEED_SERVICE_URL = 'ws://127.0.0.1:8002';
  // ---------------------------------------------------------

  useEffect(() => {
    // 1. Fetch initial posts when the component loads
    const fetchPosts = async () => {
      try {
        // Use the new URL for the post service
        const response = await axios.get(`${POST_SERVICE_URL}/posts/`);
        setPosts(response.data.reverse()); // Show newest first
      } catch (error) {
        console.error('Error fetching posts:', error);
      }
    };
    fetchPosts();

    // 2. Establish WebSocket connection for real-time updates
    // Use the new URL for the feed service, making sure to use the 'ws://' protocol
    const ws = new WebSocket(`${FEED_SERVICE_URL}/ws`);

    ws.onopen = () => {
      console.log('WebSocket connected');
    };

    ws.onmessage = (event) => {
      const newPost = JSON.parse(event.data);
      console.log('Received new status from WebSocket:', newPost);
      // Add the new post to the top of the list
      setPosts((prevPosts) => [newPost, ...prevPosts]);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
    };

    // Clean up the connection when the component unmounts
    return () => {
      ws.close();
    };
  }, []); // Empty array ensures this runs only once on mount

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!serviceName || !content) {
      alert('Please fill out all fields.');
      return;
    }
    try {
      await axios.post(`${POST_SERVICE_URL}/posts/`, {
        username: serviceName, // Backend expects 'username'
        content,
        statusLevel, // Send the new status level
      });
      // Clear the form
      setServiceName('');
      setContent('');
      setStatusLevel('INFO');
    } catch (error) {
      console.error('Error creating post:', error);
      alert('Failed to create post. See console for details.');
    }
  };

  return (
    <div className="App">
      <header>
        <h1>Live DevOps Status Dashboard</h1>
      </header>
      
      <main>
        <form onSubmit={handleSubmit} className="post-form">
          <h3>Create a New Status Update</h3>
          <input
            type="text"
            value={serviceName}
            onChange={(e) => setServiceName(e.target.value)}
            placeholder="Service Name (e.g., production-api)"
            required
          />
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Status update or error message..."
            required
          />
          <select value={statusLevel} onChange={(e) => setStatusLevel(e.target.value)}>
            <option value="INFO">INFO</option>
            <option value="WARN">WARN</option>
            <option value="ERROR">ERROR</option>
          </select>
          <button type="submit">Post Update</button>
        </form>

        <div className="feed">
          <h2>Live Feed</h2>
          {posts.map((post) => (
            // Use the statusLevel to apply a dynamic CSS class for color-coding
            <div key={`${post.id}-${post.content}`} className={`post ${post.statusLevel || 'INFO'}`}>
              <strong>{post.username}</strong>
              <p>{post.content}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  )
}

export default App
