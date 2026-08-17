/* ==========================================================================
   SAVOR & BITE - INTERACTIVE CLIENT JAVASCRIPT
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    // Auto-dismiss alert notifications after 6 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        const closeBtn = alert.querySelector('.alert-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 250);
            });
        }
        setTimeout(() => {
            if (document.body.contains(alert)) {
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 250);
            }
        }, 6000);
    });

    // Quantity selector buttons (+ / -) on food detail page & cart
    const qtyControls = document.querySelectorAll('.cart-qty-control, .qty-selector');
    qtyControls.forEach(control => {
        const minusBtn = control.querySelector('.qty-minus');
        const plusBtn = control.querySelector('.qty-plus');
        const input = control.querySelector('.qty-input');

        if (minusBtn && plusBtn && input) {
            minusBtn.addEventListener('click', () => {
                let currentVal = parseInt(input.value) || 1;
                if (currentVal > 1) {
                    input.value = currentVal - 1;
                    if (input.form && control.classList.contains('cart-qty-control')) {
                        input.form.submit();
                    }
                }
            });

            plusBtn.addEventListener('click', () => {
                let currentVal = parseInt(input.value) || 1;
                input.value = currentVal + 1;
                if (input.form && control.classList.contains('cart-qty-control')) {
                    input.form.submit();
                }
            });
        }
    });

    // Confirmation dialogs
    const confirmButtons = document.querySelectorAll('[data-confirm]');
    confirmButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            const message = button.getAttribute('data-confirm') || 'Are you sure you want to perform this action?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
});
