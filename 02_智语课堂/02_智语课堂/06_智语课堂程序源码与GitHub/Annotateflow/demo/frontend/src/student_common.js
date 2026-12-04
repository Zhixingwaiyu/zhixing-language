const studentSidebarCSS = `
<style>
.stu-sidebar {
  width: 240px;
  background: #fff;
  border-right: 1px solid #e6ebf6;
  padding: 18px 16px 14px;
  display: flex;
  flex-direction: column;
  gap: 18px;
  flex-shrink: 0;
  z-index: 100;
  height: 100vh;
  box-sizing: border-box;
}

.stu-brand {
  padding: 8px 8px 2px;
}

.stu-brand img {
  width: 156px;
  height: auto;
  display: block;
}

.stu-menu,
.stu-menu-bottom {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.stu-menu-section {
  margin-top: 2px;
  padding-top: 14px;
  border-top: 1px solid #e6ebf6;
}

.stu-item {
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 12px;
  font-size: 14px;
  color: #5f6f98;
  text-decoration: none;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
  font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
}

.stu-item i {
  width: 16px;
  height: 16px;
  font-size: 16px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: currentColor;
  opacity: 0.92;
}

.stu-item:hover {
  background: #f5f7fc;
  color: #2f6bff;
}

.stu-item.active {
  background: #2f6bff;
  color: #fff;
  font-weight: 500;
  box-shadow: 0 4px 12px rgba(47, 107, 255, 0.2);
}

.stu-item.active i {
  opacity: 1;
  color: #fff;
}

.stu-badge {
  margin-left: auto;
  background: #ff5e66;
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  min-width: 20px;
  height: 20px;
  border-radius: 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 6px;
}
.stu-sidebar-bottom {
  margin-top: auto;
  padding-top: 14px;
  border-top: 1px solid #e6ebf6;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
</style>
`;

const studentSidebarHTML = `
      <aside class="stu-sidebar" id="sidebar">
        <div class="stu-brand">
          <img src="../logo/横版" alt="智语课堂" onerror="this.src='data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'120\' height=\'30\'><text x=\'0\' y=\'20\' font-size=\'20\' font-family=\'sans-serif\' font-weight=\'bold\' fill=\'#165dff\'>智语课堂</text></svg>'"/>
        </div>
        <div class="stu-menu">
          <a href="Learning Platform.html" class="stu-item" data-page="Learning Platform"><i class="ri-computer-line"></i>学习台</a>
          <a href="Student Portal.html" class="stu-item" data-page="Student Portal"><i class="ri-book-open-line"></i>我的课程</a>
          <a href="Task Center.html" class="stu-item" data-page="Task Center"><i class="ri-todo-line"></i>任务中心</a>
          <a href="My Resources.html" class="stu-item" data-page="My Resources"><i class="ri-folder-line"></i>我的资料</a>
          <a class="stu-item"><i class="ri-time-line"></i>学习记录</a>
          <a class="stu-item"><i class="ri-file-list-3-line"></i>错题本</a>
          <a class="stu-item"><i class="ri-user-heart-line"></i>成长画像</a>
        </div>
        
        <div class="stu-menu-section">
          <div class="stu-menu-bottom">
            <a class="stu-item"><i class="ri-chat-3-line"></i>课堂互动</a>
            <a class="stu-item"><i class="ri-bar-chart-2-line"></i>学习报告</a>
          </div>
        </div>
        
        <div class="stu-sidebar-bottom">
          <a class="stu-item" id="toggleSidebar"><i class="ri-menu-fold-line"></i>收起菜单</a>
        </div>
      </aside>
`;

document.addEventListener('DOMContentLoaded', () => {
  const shell = document.querySelector('.shell');
  
  // Inject CSS
  document.head.insertAdjacentHTML('beforeend', studentSidebarCSS);

  // Remove any conflicting sidebars
  const existingSidebar = document.getElementById('sidebar');
  if (existingSidebar) {
      existingSidebar.remove();
  }

  // Inject HTML
  if (shell) {
    shell.insertAdjacentHTML('afterbegin', studentSidebarHTML);
  }

  // Determine active page
  const path = window.location.pathname;
  const pageName = decodeURIComponent(path.split('/').pop().replace('.html', ''));
  
  // Add active class
  const menuItems = document.querySelectorAll('#sidebar .stu-item[data-page]');
  menuItems.forEach(item => {
    if (item.getAttribute('data-page') === pageName) {
      item.classList.add('active');
    }
  });
});
