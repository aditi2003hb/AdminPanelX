document.addEventListener('DOMContentLoaded', function() {
    // Function to show alert messages
    function showAlert(message, type) {
        const alertContainer = document.getElementById('alertContainer');
        if (alertContainer) {
            const alert = document.createElement('div');
            alert.className = `alert alert-${type}`;
            alert.textContent = message;
            alertContainer.innerHTML = '';
            alertContainer.appendChild(alert);
            
            // Auto-remove alert after 5 seconds
            setTimeout(() => {
                alert.remove();
            }, 5000);
        }
    }

    // Function to load users for dashboard
    async function loadUsers(admin_uuid) {
        try {
            const response = await fetch(`/api/admin/${admin_uuid}/users`, {
                headers: {
                    'Authorization': `Bearer ${admin_uuid}`,
                },
            });
            
            if (response.ok) {
                const users = await response.json();
                const userList = document.getElementById('userList');
                
                if (userList) {
                    userList.innerHTML = '';
                    
                    if (users.length === 0) {
                        userList.innerHTML = '<p>No users found. Add a new user to get started.</p>';
                    } else {
                        users.forEach(user => {
                            const userItem = document.createElement('div');
                            userItem.className = 'user-item';
                            userItem.innerHTML = `
                                <div>${user.first_name} ${user.last_name}</div>
                                <div class="user-actions">
                                    <button class="btn btn-${user.is_active ? 'warning' : 'success'}" 
                                        onclick="toggleUserStatus('${admin_uuid}', ${user.id}, ${!user.is_active})">
                                        ${user.is_active ? 'Disable' : 'Enable'}
                                    </button>
                                    <button class="btn" onclick="viewUserRecords('${admin_uuid}', ${user.id})">
                                        View Records
                                    </button>
                                </div>
                            `;
                            userList.appendChild(userItem);
                        });
                    }
                }
            } else {
                console.error('Failed to load users');
                const userList = document.getElementById('userList');
                if (userList) {
                    userList.innerHTML = '<p>Failed to load users. Please try again.</p>';
                }
            }
        } catch (error) {
            console.error('Error loading users:', error);
            const userList = document.getElementById('userList');
            if (userList) {
                userList.innerHTML = '<p>An error occurred while loading users.</p>';
            }
        }
    }

    // Function to load user records
    async function loadRecords(admin_uuid, user_id) {
        try {
            const response = await fetch(`/api/admin/${admin_uuid}/user/${user_id}/records`, {
                headers: {
                    'Authorization': `Bearer ${admin_uuid}`,
                },
            });
            
            if (response.ok) {
                const records = await response.json();
                const recordsList = document.getElementById('recordsList');
                
                if (recordsList) {
                    recordsList.innerHTML = '';
                    
                    if (records.length === 0) {
                        const row = document.createElement('tr');
                        row.innerHTML = '<td colspan="6">No records found for this user.</td>';
                        recordsList.appendChild(row);
                    } else {
                        records.forEach(record => {
                            const recordItem = document.createElement('tr');
                            recordItem.innerHTML = `
                                <td>${record.product_type}</td>
                                <td>${record.quantity}</td>
                                <td>${record.weight}</td>
                                <td>${record.tax.toFixed(2)}</td>
                                <td>${new Date(record.created_date).toLocaleString()}</td>
                                <td>
                                    <a href="/update_record/${admin_uuid}/${user_id}/${record.id}" class="btn">Update</a>
                                </td>
                            `;
                            recordsList.appendChild(recordItem);
                        });
                    }
                }
            } else {
                console.error('Failed to load records');
                const recordsList = document.getElementById('recordsList');
                if (recordsList) {
                    recordsList.innerHTML = '<tr><td colspan="6">Failed to load records. Please try again.</td></tr>';
                }
            }
        } catch (error) {
            console.error('Error loading records:', error);
            const recordsList = document.getElementById('recordsList');
            if (recordsList) {
                recordsList.innerHTML = '<tr><td colspan="6">An error occurred while loading records.</td></tr>';
            }
        }
    }

    // Function to load records for a specific user in the dashboard
    async function loadUserRecordsInDashboard(admin_uuid, user_id) {
        try {
            const response = await fetch(`/api/admin/${admin_uuid}/user/${user_id}/records`, {
                headers: {
                    'Authorization': `Bearer ${admin_uuid}`,
                },
            });
            
            if (response.ok) {
                const records = await response.json();
                const userRecordsDiv = document.getElementById('userRecords');
                
                if (userRecordsDiv) {
                    if (records.length === 0) {
                        userRecordsDiv.innerHTML = '<p>No records found for this user.</p>';
                    } else {
                        // Create a table for records
                        let tableHtml = `
                            <table>
                                <thead>
                                    <tr>
                                        <th>Product Type</th>
                                        <th>Quantity</th>
                                        <th>Weight</th>
                                        <th>Tax</th>
                                        <th>Created Date</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                        `;
                        
                        records.forEach(record => {
                            tableHtml += `
                                <tr>
                                    <td>${record.product_type}</td>
                                    <td>${record.quantity}</td>
                                    <td>${record.weight}</td>
                                    <td>${record.tax.toFixed(2)}</td>
                                    <td>${new Date(record.created_date).toLocaleString()}</td>
                                    <td>
                                        <a href="/update_record/${admin_uuid}/${user_id}/${record.id}" class="btn">Update</a>
                                    </td>
                                </tr>
                            `;
                        });
                        
                        tableHtml += `
                                </tbody>
                            </table>
                        `;
                        
                        userRecordsDiv.innerHTML = tableHtml;
                    }
                }
            } else {
                console.error('Failed to load records');
                const userRecordsDiv = document.getElementById('userRecords');
                if (userRecordsDiv) {
                    userRecordsDiv.innerHTML = '<p>Failed to load records. Please try again.</p>';
                }
            }
        } catch (error) {
            console.error('Error loading records:', error);
            const userRecordsDiv = document.getElementById('userRecords');
            if (userRecordsDiv) {
                userRecordsDiv.innerHTML = '<p>An error occurred while loading records.</p>';
            }
        }
    }

    // Handle login form submission
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const name = document.getElementById('name').value;
            const uuid = document.getElementById('uuid').value;
            
            try {
                const response = await fetch('/api/login_admin', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ name, uuid }),
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    // Store admin UUID in localStorage
                    localStorage.setItem('admin_uuid', data.uuid);
                    // Redirect to dashboard
                    window.location.href = `/dashboard/${data.uuid}`;
                } else {
                    showAlert(data.detail, 'danger');
                }
            } catch (error) {
                showAlert('An error occurred. Please try again.', 'danger');
            }
        });
    }
    
    // Handle register form submission
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const name = document.getElementById('name').value;
            
            try {
                const response = await fetch('/api/register_admin', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ name }),
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    showAlert(`Admin registered successfully! Your UUID is: ${data.uuid}`, 'success');
                    // Redirect to login page after a delay
                    setTimeout(() => {
                        window.location.href = '/login';
                    }, 3000);
                } else {
                    showAlert(data.detail, 'danger');
                }
            } catch (error) {
                showAlert('An error occurred. Please try again.', 'danger');
            }
        });
    }
    
    // Handle add user form submission
    const addUserForm = document.getElementById('addUserForm');
    if (addUserForm) {
        addUserForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const admin_uuid = document.getElementById('admin_uuid').value;
            const first_name = document.getElementById('first_name').value;
            const last_name = document.getElementById('last_name').value;
            const mobile = document.getElementById('mobile').value;
            const location = document.getElementById('location').value;
            
            try {
                const response = await fetch(`/api/admin/${admin_uuid}/add_user`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${admin_uuid}`,
                    },
                    body: JSON.stringify({ first_name, last_name, mobile, location }),
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    showAlert('User added successfully!', 'success');
                    addUserForm.reset();
                    // Redirect back to dashboard
                    setTimeout(() => {
                        window.location.href = `/dashboard/${admin_uuid}`;
                    }, 1000);
                } else {
                    showAlert(data.detail, 'danger');
                }
            } catch (error) {
                showAlert('An error occurred. Please try again.', 'danger');
            }
        });
    }
    
    // Handle add record form submission
    const addRecordForm = document.getElementById('addRecordForm');
    if (addRecordForm) {
        addRecordForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const admin_uuid = document.getElementById('admin_uuid').value;
            const user_id = document.getElementById('user_id').value;
            const product_type = document.getElementById('product_type').value;
            const quantity = document.getElementById('quantity').value;
            const weight = document.getElementById('weight').value;
            
            try {
                const response = await fetch(`/api/admin/${admin_uuid}/user/${user_id}/add_record`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${admin_uuid}`,
                    },
                    body: JSON.stringify({ product_type, quantity, weight }),
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    showAlert('Record added successfully!', 'success');
                    addRecordForm.reset();
                    // Refresh records list
                    loadRecords(admin_uuid, user_id);
                } else {
                    showAlert(data.detail, 'danger');
                }
            } catch (error) {
                showAlert('An error occurred. Please try again.', 'danger');
            }
        });
    }
    
    // Handle update record form submission
    const updateRecordForm = document.getElementById('updateRecordForm');
    if (updateRecordForm) {
        updateRecordForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const admin_uuid = document.getElementById('admin_uuid').value;
            const user_id = document.getElementById('user_id').value;
            const record_id = document.getElementById('record_id').value;
            const product_type = document.getElementById('product_type').value;
            const quantity = document.getElementById('quantity').value;
            const weight = document.getElementById('weight').value;
            
            try {
                const response = await fetch(`/api/admin/${admin_uuid}/user/${user_id}/record/${record_id}/update`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${admin_uuid}`,
                    },
                    body: JSON.stringify({ product_type, quantity, weight }),
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    showAlert('Record updated successfully!', 'success');
                    // Redirect back to records page
                    window.location.href = `/user_records/${admin_uuid}/${user_id}`;
                } else {
                    showAlert(data.detail, 'danger');
                }
            } catch (error) {
                showAlert('An error occurred. Please try again.', 'danger');
            }
        });
    }
    
    // Function to toggle user status (enable/disable)
    window.toggleUserStatus = async function(admin_uuid, user_id, enable) {
        try {
            const endpoint = enable ? 'enable' : 'disable';
            const response = await fetch(`/api/admin/${admin_uuid}/user/${user_id}/${endpoint}`, {
                method: 'PUT',
                headers: {
                    'Authorization': `Bearer ${admin_uuid}`,
                },
            });
            
            if (response.ok) {
                showAlert(`User ${enable ? 'enabled' : 'disabled'} successfully!`, 'success');
                // Refresh user list
                loadUsers(admin_uuid);
            } else {
                const data = await response.json();
                showAlert(data.detail, 'danger');
            }
        } catch (error) {
            showAlert('An error occurred. Please try again.', 'danger');
        }
    };
    
    // Function to view user records
    window.viewUserRecords = function(admin_uuid, user_id) {
        window.location.href = `/user_records/${admin_uuid}/${user_id}`;
    };
    
    // Function to view user records in dashboard
    window.viewUserRecordsInDashboard = function(admin_uuid, user_id) {
        loadUserRecordsInDashboard(admin_uuid, user_id);
    };
    
    // Initialize dashboard if on dashboard page
    const adminUuid = window.adminUuid || localStorage.getItem('admin_uuid');
    const dashboardElement = document.getElementById('dashboard');
    if (dashboardElement && adminUuid) {
        loadUsers(adminUuid);
    }
    
    // Initialize records page if on records page
    const recordsElement = document.getElementById('recordsPage');
    if (recordsElement && adminUuid) {
        const urlParams = new URLSearchParams(window.location.search);
        const userId = urlParams.get('user_id');
        if (userId) {
            loadRecords(adminUuid, userId);
        }
    }
});