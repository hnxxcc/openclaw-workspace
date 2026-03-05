// Clawdbot Browser Relay - Popup Script

let isActive = false;
let currentTabId = null;

// DOM elements
const statusIndicator = document.getElementById('statusIndicator');
const statusText = document.getElementById('statusText');
const tabIdText = document.getElementById('tabIdText');
const actionButton = document.getElementById('actionButton');
const detachButton = document.getElementById('detachButton');

// Initialize
updateUI();

// Action button click handler
actionButton.addEventListener('click', async () => {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    if (!tab) {
      alert('无法获取当前标签页');
      return;
    }
    
    // Attach to the tab
    await chrome.runtime.sendMessage({ 
      action: 'attach', 
      tabId: tab.id 
    });
    
    // Set active state
    await chrome.runtime.sendMessage({ 
      action: 'setActive', 
      value: true 
    });
    
    updateUI();
  } catch (error) {
    console.error('[Clawdbot] Attach failed:', error);
    alert('附加失败：' + error.message);
  }
});

// Detach button click handler
detachButton.addEventListener('click', async () => {
  try {
    if (currentTabId) {
      await chrome.runtime.sendMessage({ 
        action: 'detach', 
        tabId: currentTabId 
      });
    }
    
    await chrome.runtime.sendMessage({ 
      action: 'setActive', 
      value: false 
    });
    
    updateUI();
  } catch (error) {
    console.error('[Clawdbot] Detach failed:', error);
    alert('分离失败：' + error.message);
  }
});

// Update UI based on state
async function updateUI() {
  try {
    const status = await chrome.runtime.sendMessage({ action: 'getStatus' });
    
    isActive = status.isActive;
    currentTabId = status.currentTabId;
    
    if (isActive) {
      // Active state
      statusIndicator.className = 'status-indicator active';
      statusText.textContent = '已连接';
      tabIdText.textContent = currentTabId || '-';
      actionButton.classList.add('hidden');
      detachButton.classList.remove('hidden');
      actionButton.disabled = true;
    } else {
      // Inactive state
      statusIndicator.className = 'status-indicator inactive';
      statusText.textContent = '未连接';
      tabIdText.textContent = '-';
      actionButton.classList.remove('hidden');
      detachButton.classList.add('hidden');
      actionButton.disabled = false;
    }
  } catch (error) {
    console.error('[Clawdbot] Get status failed:', error);
  }
}

// Listen for background messages
chrome.runtime.onMessage.addListener((message) => {
  if (message.action === 'attached' || message.action === 'detached') {
    updateUI();
  }
});
