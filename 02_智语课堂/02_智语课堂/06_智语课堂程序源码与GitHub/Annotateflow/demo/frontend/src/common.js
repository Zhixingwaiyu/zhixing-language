const sidebarHTML = `
      <aside class="sidebar" id="sidebar">
        <div class="brand">
          <img src="../logo/横版" alt="智语课堂" onerror="this.src='data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'120\' height=\'30\'><text x=\'0\' y=\'20\' font-size=\'20\' font-family=\'sans-serif\' font-weight=\'bold\' fill=\'#165dff\'>智语课堂</text></svg>'"/>
        </div>
        <div class="menu">
          <a class="menu-item"><i class="ri-macbook-line"></i><span>课程控制台</span></a>
          <a class="menu-item"><i class="ri-dashboard-line"></i><span>课程概览</span></a>
          <a class="menu-item"><i class="ri-team-line"></i><span>班级管理</span></a>
          <a class="menu-item"><i class="ri-calendar-todo-line"></i><span>课次管理</span></a>
          
          <div class="menu-group-title">备课</div>
          <a class="menu-item"><i class="ri-file-text-line"></i><span>材料中心</span></a>
          <a href="Target Settings.html" class="menu-item" data-page="Target Settings"><i class="ri-focus-3-line"></i><span>目标与权重</span></a>
          <a href="Plan Generator.html" class="menu-item" data-page="Plan Generator"><i class="ri-magic-line"></i><span>方案生成</span></a>
          <a href="Workflow orchestration.html" class="menu-item" data-page="Workflow orchestration"><i class="ri-flow-chart"></i><span>工作流编排</span></a>
          
          <div class="menu-group-title">授课</div>
          <a href="Live Assistant.html" class="menu-item" data-page="Live Assistant"><i class="ri-slideshow-line"></i><span style="display:flex; justify-content:space-between; width:100%; align-items:center;">课中实时辅助 <span class="live-badge" style="display:none; background:rgba(255,255,255,0.2); font-size:10px; padding:2px 6px; border-radius:10px;">实时中</span></span></a>
          
          <div class="menu-group-title">课后</div>
          <a href="Post-Class Analysis.html" class="menu-item" data-page="Post-Class Analysis"><i class="ri-bar-chart-box-line"></i><span>课后分析</span></a>
          
          <div class="menu-group-title">管理</div>
          <a class="menu-item"><i class="ri-folder-2-line"></i><span>资源库</span></a>
          <a class="menu-item"><i class="ri-settings-3-line"></i><span>设置中心</span></a>
        </div>
        <div class="sidebar-bottom">
          <a class="menu-item" id="toggleSidebar" style="cursor: pointer;"><i class="ri-menu-fold-line"></i><span class="collapse-text">收起菜单</span></a>
        </div>
      </aside>
`;

document.addEventListener('DOMContentLoaded', () => {
  // Inject the sidebar HTML into the shell wrapper
  const shell = document.querySelector('.shell');
  if (shell && !document.getElementById('sidebar')) {
    shell.insertAdjacentHTML('afterbegin', sidebarHTML);
  }

  // Determine active page from the URL path
  const path = window.location.pathname;
  const pageName = decodeURIComponent(path.split('/').pop().replace('.html', ''));
  
  // Highlight active menu item
  const menuItems = document.querySelectorAll('#sidebar .menu-item[data-page]');
  menuItems.forEach(item => {
    if (item.getAttribute('data-page') === pageName) {
      item.classList.add('active');
      
      // If it's the live assistant, show the real-time badge
      if (pageName === 'Live Assistant') {
        const badge = item.querySelector('.live-badge');
        if (badge) badge.style.display = 'block';
      }
    }
  });

  // Add event listener for sidebar toggle
  const toggleBtn = document.getElementById('toggleSidebar');
  const sidebar = document.getElementById('sidebar');

  if (toggleBtn && sidebar) {
    const toggleIcon = toggleBtn.querySelector('i');
    
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('collapsed');
      
      // Update the toggle icon
      if (sidebar.classList.contains('collapsed')) {
        toggleIcon.className = 'ri-menu-unfold-line';
      } else {
        toggleIcon.className = 'ri-menu-fold-line';
      }
    });
  }
});
