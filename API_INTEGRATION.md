# Frontend-Backend Integration Guide

This guide shows how to integrate your frontend HTML pages with the Django backend API.

## API Base URL

```
http://localhost:8000/api/auth/
```

## Student Registration

Update `Main Frontend/pages/auth/sregister.html`:

```javascript
<form id="studentRegisterForm">
  <input type="text" id="fullName" placeholder="Full Name" required>
  <input type="text" id="phone" placeholder="Phone No." required>
  <input type="email" id="email" placeholder="Email" required>
  <input type="password" id="password" placeholder="Password" required>
  <input type="password" id="confirmPassword" placeholder="Confirm Password" required>
  <button type="submit">Register</button>
</form>

<script>
document.getElementById('studentRegisterForm').addEventListener('submit', async function(e) {
  e.preventDefault();
  
  const formData = {
    phone: document.getElementById('phone').value,
    email: document.getElementById('email').value,
    full_name: document.getElementById('fullName').value,
    password: document.getElementById('password').value,
    confirm_password: document.getElementById('confirmPassword').value,
    enrollment_number: '',
    course: '',
    semester: ''
  };

  try {
    const response = await fetch('http://localhost:8000/api/auth/register/student/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(formData)
    });

    const data = await response.json();
    
    if (response.ok) {
      alert('Registration successful!');
      window.location.href = '../../pages/student/index.html';
    } else {
      alert('Registration failed: ' + JSON.stringify(data));
    }
  } catch (error) {
    alert('Error: ' + error.message);
  }
});
</script>
```

## Student Login

Update `Main Frontend/pages/auth/slogin.html`:

```javascript
<form id="studentLoginForm">
  <input type="text" id="phone" placeholder="Phone No." required>
  <input type="password" id="password" placeholder="Password" required>
  <button type="submit">Login</button>
</form>

<script>
document.getElementById('studentLoginForm').addEventListener('submit', async function(e) {
  e.preventDefault();
  
  const formData = {
    phone: document.getElementById('phone').value,
    password: document.getElementById('password').value
  };

  try {
    const response = await fetch('http://localhost:8000/api/auth/login/student/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include', // Important for session cookies
      body: JSON.stringify(formData)
    });

    const data = await response.json();
    
    if (response.ok) {
      // Store user data in localStorage if needed
      localStorage.setItem('user', JSON.stringify(data.user));
      window.location.href = '../../pages/student/index.html';
    } else {
      alert('Login failed: ' + JSON.stringify(data));
    }
  } catch (error) {
    alert('Error: ' + error.message);
  }
});
</script>
```

## Faculty Registration

Update `Main Frontend/pages/auth/fregister.html`:

```javascript
<form id="facultyRegisterForm">
  <input type="text" id="fullName" placeholder="Full Name" required>
  <input type="text" id="phone" placeholder="Phone No." required>
  <input type="email" id="email" placeholder="Email" required>
  <input type="password" id="password" placeholder="Password" required>
  <input type="password" id="confirmPassword" placeholder="Confirm Password" required>
  <button type="submit">Register</button>
</form>

<script>
document.getElementById('facultyRegisterForm').addEventListener('submit', async function(e) {
  e.preventDefault();
  
  const formData = {
    phone: document.getElementById('phone').value,
    email: document.getElementById('email').value,
    full_name: document.getElementById('fullName').value,
    password: document.getElementById('password').value,
    confirm_password: document.getElementById('confirmPassword').value,
    employee_id: '',
    department: '',
    designation: ''
  };

  try {
    const response = await fetch('http://localhost:8000/api/auth/register/faculty/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(formData)
    });

    const data = await response.json();
    
    if (response.ok) {
      alert('Registration successful!');
      window.location.href = '../../pages/faculty/faculty-dashboard.html';
    } else {
      alert('Registration failed: ' + JSON.stringify(data));
    }
  } catch (error) {
    alert('Error: ' + error.message);
  }
});
</script>
```

## Faculty Login

Update `Main Frontend/pages/auth/flogin.html`:

```javascript
<form id="facultyLoginForm">
  <input type="text" id="phone" placeholder="Phone No." required>
  <input type="password" id="password" placeholder="Password" required>
  <button type="submit">Login</button>
</form>

<script>
document.getElementById('facultyLoginForm').addEventListener('submit', async function(e) {
  e.preventDefault();
  
  const formData = {
    phone: document.getElementById('phone').value,
    password: document.getElementById('password').value
  };

  try {
    const response = await fetch('http://localhost:8000/api/auth/login/faculty/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include', // Important for session cookies
      body: JSON.stringify(formData)
    });

    const data = await response.json();
    
    if (response.ok) {
      // Store user data in localStorage if needed
      localStorage.setItem('user', JSON.stringify(data.user));
      window.location.href = '../../pages/faculty/faculty-dashboard.html';
    } else {
      alert('Login failed: ' + JSON.stringify(data));
    }
  } catch (error) {
    alert('Error: ' + error.message);
  }
});
</script>
```

## Getting User Profile

To get the current user's profile after login:

```javascript
// For Student
fetch('http://localhost:8000/api/auth/profile/student/', {
  method: 'GET',
  credentials: 'include'
})
.then(response => response.json())
.then(data => {
  console.log('Student Profile:', data);
});

// For Faculty
fetch('http://localhost:8000/api/auth/profile/faculty/', {
  method: 'GET',
  credentials: 'include'
})
.then(response => response.json())
.then(data => {
  console.log('Faculty Profile:', data);
});
```

## Logout

```javascript
fetch('http://localhost:8000/api/auth/logout/', {
  method: 'POST',
  credentials: 'include'
})
.then(response => response.json())
.then(data => {
  localStorage.removeItem('user');
  window.location.href = '../../pages/auth/loginas.html';
});
```

## Important Notes

1. **CORS**: The backend is configured to allow requests from any origin in development. Make sure to restrict this in production.

2. **Session Cookies**: Use `credentials: 'include'` in fetch requests to send and receive cookies for session authentication.

3. **Error Handling**: Always check `response.ok` before processing the response data.

4. **Phone Number Format**: Phone numbers should be 9-15 digits. You can include country code with + prefix.

5. **Password Requirements**: Minimum 6 characters (can be adjusted in settings).

