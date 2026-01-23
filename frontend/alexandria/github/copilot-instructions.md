# Books Frontend Guidelines

## Tech Stack
- React with TypeScript
- Tailwind CSS for styling
- Lucide-React for icons

## UI Components Rules
- **Book Cards:** Always include the `status` badge with colors: 
  - available: green, borrowed: red, reserved: yellow.
- **Empty States:** If a book list is empty, always suggest a "No books found" illustration or message.
- **Images:** Use an `aspect-[2/3]` ratio for book covers to maintain a consistent "book" look.
- **Modals:** Use a headless UI pattern for "Book Detail" views.

## Component Structure
- Use functional components with arrow functions.
- Destructure props in the function signature.
- Place shared UI components in `/components/ui` and feature-specific ones in `/features/books`.

## Backend Integration Rules
- **Base URL:** Always use `process.env.VITE_API_URL` (for Vite) or `process.env.NEXT_PUBLIC_API_URL`.
- **API Client:** Use a central `axios` instance located at `src/api/apiClient.ts`.
- **Error Handling:** Every API call must be wrapped in a try/catch block with a standardized error logger.
- **Data Mapping:** Convert backend snake_case keys (if any) to frontend camelCase using a mapper function.
- **Naming Convention:** Prefix API services with `fetch`, `update`, `delete`, or `create` (e.g., `fetchBooks`).