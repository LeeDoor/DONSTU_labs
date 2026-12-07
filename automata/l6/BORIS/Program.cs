using System;

namespace Boris;

internal static class Program
{
    private static int Main()
    {
        try
        {
            Automaton automaton = AutomatonReader.Read(Console.In);
            Automaton minimized = automaton.Minimize();

            Renderer.Render(automaton, "automaton");
            Renderer.Render(minimized, "minimized");
            minimized.Print(Console.Out);

            Console.Error.WriteLine("Images written: automaton.png, minimized.png");
        }
        catch (Exception exception)
        {
            Console.Error.WriteLine("Error: " + exception.Message);
            return 1;
        }

        return 0;
    }
}
