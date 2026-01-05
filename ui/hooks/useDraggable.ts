import { useState, useEffect, useCallback, useRef, RefObject } from 'react';

export const useDraggable = (ref: RefObject<HTMLElement | null>, initialPosition = { x: 20, y: 100 }) => {
    const [position, setPosition] = useState(initialPosition);
    const [isDragging, setIsDragging] = useState(false);

    // Refs for performance and avoiding closure staleness
    const dragInfo = useRef({
        isDragging: false,
        offset: { x: 0, y: 0 },
        lastPosition: initialPosition
    });

    const onMouseMove = useCallback((e: MouseEvent) => {
        if (!dragInfo.current.isDragging) return;

        // Use requestAnimationFrame for smoother updates
        window.requestAnimationFrame(() => {
            if (!dragInfo.current.isDragging) return;

            const newX = e.clientX - dragInfo.current.offset.x;
            const newY = e.clientY - dragInfo.current.offset.y;

            const newPos = { x: newX, y: newY };
            dragInfo.current.lastPosition = newPos;
            setPosition(newPos);
        });
    }, []);

    const onMouseUp = useCallback(() => {
        dragInfo.current.isDragging = false;
        setIsDragging(false);
        document.body.style.userSelect = '';

        window.removeEventListener('mousemove', onMouseMove);
        window.removeEventListener('mouseup', onMouseUp);
    }, [onMouseMove]);

    const onMouseDown = useCallback((e: React.MouseEvent) => {
        if (!ref.current) return;

        dragInfo.current.isDragging = true;
        dragInfo.current.offset = {
            x: e.clientX - dragInfo.current.lastPosition.x,
            y: e.clientY - dragInfo.current.lastPosition.y
        };

        setIsDragging(true);
        document.body.style.userSelect = 'none';

        window.addEventListener('mousemove', onMouseMove);
        window.addEventListener('mouseup', onMouseUp);
    }, [onMouseMove, onMouseUp, ref]);

    // Cleanup on unmount
    useEffect(() => {
        return () => {
            window.removeEventListener('mousemove', onMouseMove);
            window.removeEventListener('mouseup', onMouseUp);
        };
    }, [onMouseMove, onMouseUp]);

    return { position, onMouseDown, isDragging };
};
